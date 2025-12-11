from flask import Blueprint, render_template
from flask_login import login_required
from warehouse_wms.utils import staff_required
from warehouse_wms.models import Product, StockTransaction, Supplier, WarehouseLocation, User
from warehouse_wms.extensions import db
from sqlalchemy import func, desc

dashboard_bp = Blueprint('dashboard', __name__, template_folder='templates')

@dashboard_bp.route("/")
@login_required
@staff_required
def index():
    # Summarize total products
    total_products_count = db.session.query(func.sum(Product.quantity)).scalar() or 0
    unique_products_count = Product.query.count()
    
    # Stock alerts (low-stock products)
    low_stock_products = Product.query.filter(Product.quantity <= Product.reorder_threshold).limit(5).all()

    # Recent activity (last 5 stock transactions)
    recent_transactions = StockTransaction.query.order_by(desc(StockTransaction.timestamp)).limit(5).all()

    # Other summary data
    total_suppliers = Supplier.query.count()
    total_locations = WarehouseLocation.query.count()
    total_users = User.query.count()

    context = {
        'title': 'Dashboard',
        'total_products_count': total_products_count,
        'unique_products_count': unique_products_count,
        'low_stock_products': low_stock_products,
        'recent_transactions': recent_transactions,
        'total_suppliers': total_suppliers,
        'total_locations': total_locations,
        'total_users': total_users
    }
    return render_template('dashboard/index.html', **context)
