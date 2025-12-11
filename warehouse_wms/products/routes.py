from flask import Blueprint, render_template, session, flash, redirect, url_for, request
from flask_login import login_required
from warehouse_wms.models import Product
from warehouse_wms.utils import staff_required

products_bp = Blueprint('products', __name__, template_folder='templates')

@products_bp.route("/")
@login_required
@staff_required
def index():
    page = request.args.get('page', 1, type=int)
    search_query = request.args.get('search', '', type=str)
    
    products_query = Product.query
    if search_query:
        products_query = products_query.filter(
            Product.name.ilike(f'%{search_query}%') |
            Product.sku.ilike(f'%{search_query}%') |
            Product.category.ilike(f'%{search_query}%')
        )
        
    products = products_query.paginate(page=page, per_page=10) # 10 products per page

    return render_template('products/list.html', title='Products', products=products, search_query=search_query)

@products_bp.route("/view/<int:product_id>")
@login_required
@staff_required
def view_product(product_id):
    product = Product.query.get_or_404(product_id)

    # Implement session tracking for last viewed products
    if 'recent_products' not in session:
        session['recent_products'] = []
    
    recent_products = session['recent_products']
    
    # Remove product if already in list to move it to the front
    if product_id in recent_products:
        recent_products.remove(product_id)
    
    # Add product ID to the front of the list
    recent_products.insert(0, product_id)
    
    # Keep only the last 5 viewed products
    session['recent_products'] = recent_products[:5]

    flash(f"You recently viewed {product.name}", 'info')
    return render_template('products/view.html', title=product.name, product=product)

# ... (other routes like add, edit, delete will go here for UI later)
