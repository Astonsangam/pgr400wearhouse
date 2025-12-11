from flask import Blueprint, request, jsonify
from warehouse_wms.models import Product, Supplier, WarehouseLocation
from warehouse_wms.extensions import db
from warehouse_wms.utils import role_required
from flask_login import login_required
from datetime import datetime

api_products_bp = Blueprint('api_products', __name__)

@api_products_bp.route("/", methods=['GET'])
@login_required
@role_required("Staff") # Staff can view products
def get_products():
    products = Product.query.all()
    products_data = []
    for product in products:
        products_data.append({
            'id': product.id,
            'name': product.name,
            'category': product.category,
            'sku': product.sku,
            'quantity': product.quantity,
            'price': product.price,
            'reorder_threshold': product.reorder_threshold,
            'expiry_date': product.expiry_date.isoformat() if product.expiry_date else None,
            'barcode_data': product.barcode_data,
            'supplier_id': product.supplier_id,
            'supplier_name': product.supplier.name,
            'location_id': product.location_id,
            'location_name': product.location.name
        })
    return jsonify(products_data), 200

@api_products_bp.route("/low_stock", methods=['GET'])
@login_required
@role_required("Staff") # Staff can view low stock products
def get_low_stock_products():
    low_stock_products = Product.query.filter(Product.quantity <= Product.reorder_threshold).all()
    products_data = []
    for product in low_stock_products:
        products_data.append({
            'id': product.id,
            'name': product.name,
            'category': product.category,
            'sku': product.sku,
            'quantity': product.quantity,
            'reorder_threshold': product.reorder_threshold,
            'supplier_name': product.supplier.name,
            'location_name': product.location.name
        })
    return jsonify(products_data), 200


@api_products_bp.route("/", methods=['POST'])
@login_required
@role_required("Admin") # Only Admin can add products
def add_product():
    data = request.get_json()
    if not data:
        return jsonify({"message": "Invalid JSON"}), 400

    name = data.get('name')
    category = data.get('category')
    sku = data.get('sku')
    quantity = data.get('quantity', 0)
    price = data.get('price')
    reorder_threshold = data.get('reorder_threshold', 10)
    expiry_date = data.get('expiry_date') # ISO format string
    barcode_data = data.get('barcode_data')
    supplier_id = data.get('supplier_id')
    location_id = data.get('location_id')

    if not all([name, sku, supplier_id, location_id]):
        return jsonify({"message": "Missing name, SKU, supplier_id, or location_id"}), 400

    if Product.query.filter_by(sku=sku).first():
        return jsonify({"message": "Product with this SKU already exists"}), 409

    supplier = Supplier.query.get(supplier_id)
    if not supplier:
        return jsonify({"message": "Supplier not found"}), 404

    location = WarehouseLocation.query.get(location_id)
    if not location:
        return jsonify({"message": "Warehouse location not found"}), 404
    
    if expiry_date:
        try:
            expiry_date = datetime.fromisoformat(expiry_date)
        except ValueError:
            return jsonify({"message": "Invalid expiry_date format. Use ISO format (YYYY-MM-DDTHH:MM:SS)"}), 400

    new_product = Product(
        name=name,
        category=category,
        sku=sku,
        quantity=quantity,
        price=price,
        reorder_threshold=reorder_threshold,
        expiry_date=expiry_date,
        barcode_data=barcode_data,
        supplier=supplier,
        location=location
    )

    try:
        db.session.add(new_product)
        db.session.commit()
        return jsonify({"message": "Product added successfully", "product_id": new_product.id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Error adding product", "error": str(e)}), 500


@api_products_bp.route("/<int:product_id>", methods=['PUT'])
@login_required
@role_required("Admin") # Only Admin can update products
def update_product(product_id):
    product = Product.query.get_or_404(product_id)
    data = request.get_json()
    if not data:
        return jsonify({"message": "Invalid JSON"}), 400

    # Update fields if provided in data
    product.name = data.get('name', product.name)
    product.category = data.get('category', product.category)
    
    new_sku = data.get('sku', product.sku)
    if new_sku != product.sku and Product.query.filter_by(sku=new_sku).first():
        return jsonify({"message": "Product with this SKU already exists"}), 409
    product.sku = new_sku

    product.quantity = data.get('quantity', product.quantity)
    product.price = data.get('price', product.price)
    product.reorder_threshold = data.get('reorder_threshold', product.reorder_threshold)
    
    expiry_date = data.get('expiry_date')
    if expiry_date:
        try:
            product.expiry_date = datetime.fromisoformat(expiry_date)
        except ValueError:
            return jsonify({"message": "Invalid expiry_date format. Use ISO format (YYYY-MM-DDTHH:MM:SS)"}), 400
    elif expiry_date is not None: # Allow clearing expiry date
        product.expiry_date = None

    product.barcode_data = data.get('barcode_data', product.barcode_data)
    
    supplier_id = data.get('supplier_id')
    if supplier_id:
        supplier = Supplier.query.get(supplier_id)
        if not supplier:
            return jsonify({"message": "Supplier not found"}), 404
        product.supplier = supplier

from flask import Blueprint, request, jsonify, current_app
from warehouse_wms.models import Product, Supplier, WarehouseLocation
from warehouse_wms.extensions import db
from warehouse_wms.utils import role_required
from flask_login import login_required, current_user
from datetime import datetime

api_products_bp = Blueprint('api_products', __name__)

@api_products_bp.route("/", methods=['GET'])
@login_required
@role_required("Staff") # Staff can view products
def get_products():
    products = Product.query.all()
    products_data = []
    for product in products:
        products_data.append({
            'id': product.id,
            'name': product.name,
            'category': product.category,
            'sku': product.sku,
            'quantity': product.quantity,
            'price': product.price,
            'reorder_threshold': product.reorder_threshold,
            'expiry_date': product.expiry_date.isoformat() if product.expiry_date else None,
            'barcode_data': product.barcode_data,
            'supplier_id': product.supplier_id,
            'supplier_name': product.supplier.name,
            'location_id': product.location_id,
            'location_name': product.location.name
        })
    current_app.logger.info(f'User {current_user.username} (ID: {current_user.id}) accessed product list API.')
    return jsonify(products_data), 200

@api_products_bp.route("/low_stock", methods=['GET'])
@login_required
@role_required("Staff") # Staff can view low stock products
def get_low_stock_products():
    low_stock_products = Product.query.filter(Product.quantity <= Product.reorder_threshold).all()
    products_data = []
    for product in low_stock_products:
        products_data.append({
            'id': product.id,
            'name': product.name,
            'category': product.category,
            'sku': product.sku,
            'quantity': product.quantity,
            'reorder_threshold': product.reorder_threshold,
            'supplier_name': product.supplier.name,
            'location_name': product.location.name
        })
    current_app.logger.info(f'User {current_user.username} (ID: {current_user.id}) accessed low stock product list API.')
    return jsonify(products_data), 200


@api_products_bp.route("/", methods=['POST'])
@login_required
@role_required("Admin") # Only Admin can add products
def add_product():
    data = request.get_json()
    if not data:
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted to add product with invalid JSON.')
        return jsonify({"message": "Invalid JSON"}), 400

    name = data.get('name')
    category = data.get('category')
    sku = data.get('sku')
    quantity = data.get('quantity', 0)
    price = data.get('price')
    reorder_threshold = data.get('reorder_threshold', 10)
    expiry_date = data.get('expiry_date') # ISO format string
    barcode_data = data.get('barcode_data')
    supplier_id = data.get('supplier_id')
    location_id = data.get('location_id')

    if not all([name, sku, supplier_id, location_id]):
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted to add product with missing data.')
        return jsonify({"message": "Missing name, SKU, supplier_id, or location_id"}), 400

    if Product.query.filter_by(sku=sku).first():
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted to add product with existing SKU: {sku}.')
        return jsonify({"message": "Product with this SKU already exists"}), 409

    supplier = Supplier.query.get(supplier_id)
    if not supplier:
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted to add product with non-existent supplier_id: {supplier_id}.')
        return jsonify({"message": "Supplier not found"}), 404

    location = WarehouseLocation.query.get(location_id)
    if not location:
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted to add product with non-existent location_id: {location_id}.')
        return jsonify({"message": "Warehouse location not found"}), 404
    
    if expiry_date:
        try:
            expiry_date = datetime.fromisoformat(expiry_date)
        except ValueError:
            current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) provided invalid expiry_date format for product: {name}.')
            return jsonify({"message": "Invalid expiry_date format. Use ISO format (YYYY-MM-DDTHH:MM:SS)"}), 400

    new_product = Product(
        name=name,
        category=category,
        sku=sku,
        quantity=quantity,
        price=price,
        reorder_threshold=reorder_threshold,
        expiry_date=expiry_date,
        barcode_data=barcode_data,
        supplier=supplier,
        location=location
    )

    try:
        db.session.add(new_product)
        db.session.commit()
        current_app.logger.info(f'User {current_user.username} (ID: {current_user.id}) added product: {new_product.name} (ID: {new_product.id}).')
        return jsonify({"message": "Product added successfully", "product_id": new_product.id}), 201
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'User {current_user.username} (ID: {current_user.id}) failed to add product: {name}. Error: {e}', exc_info=True)
        return jsonify({"message": "Error adding product", "error": str(e)}), 500


@api_products_bp.route("/<int:product_id>", methods=['PUT'])
@login_required
@role_required("Admin") # Only Admin can update products
def update_product(product_id):
    product = Product.query.get_or_404(product_id)
    data = request.get_json()
    if not data:
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted to update product {product_id} with invalid JSON.')
        return jsonify({"message": "Invalid JSON"}), 400

    # Update fields if provided in data
    product.name = data.get('name', product.name)
    product.category = data.get('category', product.category)
    
    new_sku = data.get('sku', product.sku)
    if new_sku != product.sku and Product.query.filter_by(sku=new_sku).first():
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted to update product {product_id} with existing SKU: {new_sku}.')
        return jsonify({"message": "Product with this SKU already exists"}), 409
    product.sku = new_sku

    product.quantity = data.get('quantity', product.quantity)
    product.price = data.get('price', product.price)
    product.reorder_threshold = data.get('reorder_threshold', product.reorder_threshold)
    
    expiry_date = data.get('expiry_date')
    if expiry_date:
        try:
            product.expiry_date = datetime.fromisoformat(expiry_date)
        except ValueError:
            current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) provided invalid expiry_date format for product: {product.name}.')
            return jsonify({"message": "Invalid expiry_date format. Use ISO format (YYYY-MM-DDTHH:MM:SS)"}), 400
    elif expiry_date is not None: # Allow clearing expiry date
        product.expiry_date = None

    product.barcode_data = data.get('barcode_data', product.barcode_data)
    
    supplier_id = data.get('supplier_id')
    if supplier_id:
        supplier = Supplier.query.get(supplier_id)
        if not supplier:
            current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted to update product {product_id} with non-existent supplier_id: {supplier_id}.')
            return jsonify({"message": "Supplier not found"}), 404
        product.supplier = supplier

    location_id = data.get('location_id')
    if location_id:
        location = WarehouseLocation.query.get(location_id)
        if not location:
            current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted to update product {product_id} with non-existent location_id: {location_id}.')
            return jsonify({"message": "Warehouse location not found"}), 404
        product.location = location

    try:
        db.session.commit()
        current_app.logger.info(f'User {current_user.username} (ID: {current_user.id}) updated product: {product.name} (ID: {product.id}).')
        return jsonify({"message": f"Product {product_id} updated successfully"}), 200
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'User {current_user.username} (ID: {current_user.id}) failed to update product: {product.name} (ID: {product.id}). Error: {e}', exc_info=True)
        return jsonify({"message": "Error updating product", "error": str(e)}), 500

@api_products_bp.route("/<int:product_id>", methods=['DELETE'])
@login_required
@role_required("Admin") # Only Admin can delete products
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    
    try:
        db.session.delete(product)
        db.session.commit()
        current_app.logger.info(f'User {current_user.username} (ID: {current_user.id}) deleted product: {product.name} (ID: {product.id}).')
        return jsonify({"message": f"Product {product_id} deleted successfully"}), 200
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'User {current_user.username} (ID: {current_user.id}) failed to delete product: {product.name} (ID: {product.id}). Error: {e}', exc_info=True)
        return jsonify({"message": "Error deleting product", "error": str(e)}), 500

    try:
        db.session.commit()
        return jsonify({"message": f"Product {product_id} updated successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Error updating product", "error": str(e)}), 500

@api_products_bp.route("/<int:product_id>", methods=['DELETE'])
@login_required
@role_required("Admin") # Only Admin can delete products
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    
    try:
        db.session.delete(product)
        db.session.commit()
        return jsonify({"message": f"Product {product_id} deleted successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Error deleting product", "error": str(e)}), 500
