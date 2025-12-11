from flask import Blueprint, request, jsonify, current_app
from warehouse_wms.models import Product, StockTransaction
from warehouse_wms.extensions import db
from warehouse_wms.utils import role_required
from flask_login import login_required, current_user
from datetime import datetime

api_stock_bp = Blueprint('api_stock', __name__)

@api_stock_bp.route("/in", methods=['POST'])
@login_required
@role_required("Staff") # Staff can perform stock-in operations
def stock_in():
    data = request.get_json()
    if not data:
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted stock-in with invalid JSON.')
        return jsonify({"message": "Invalid JSON"}), 400

    product_id = data.get('product_id')
    quantity = data.get('quantity')
    notes = data.get('notes')

    if not all([product_id, quantity]):
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted stock-in with missing product_id or quantity.')
        return jsonify({"message": "Missing product_id or quantity"}), 400
    
    if not isinstance(quantity, int) or quantity <= 0:
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted stock-in with invalid quantity: {quantity}.')
        return jsonify({"message": "Quantity must be a positive integer"}), 400

    product = Product.query.get(product_id)
    if not product:
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted stock-in for non-existent product_id: {product_id}.')
        return jsonify({"message": "Product not found"}), 404
    
    # Update product quantity
    product.quantity += quantity

    # Create stock transaction record
    transaction = StockTransaction(
        product_id=product.id,
        user_id=current_user.id,
        transaction_type='in',
        quantity_changed=quantity,
        timestamp=datetime.utcnow(),
        notes=notes
    )

    try:
        db.session.add(transaction)
        db.session.commit()
        current_app.logger.info(f'User {current_user.username} (ID: {current_user.id}) performed stock-in for product {product.name} (ID: {product.id}), quantity: {quantity}. New quantity: {product.quantity}.')
        return jsonify({"message": f"Stock-in successful for product {product.name}", "new_quantity": product.quantity}), 200
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'User {current_user.username} (ID: {current_user.id}) failed stock-in for product {product.name} (ID: {product.id}), quantity: {quantity}. Error: {e}', exc_info=True)
        return jsonify({"message": "Error processing stock-in", "error": str(e)}), 500


@api_stock_bp.route("/out", methods=['POST'])
@login_required
@role_required("Staff") # Staff can perform stock-out operations
def stock_out():
    data = request.get_json()
    if not data:
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted stock-out with invalid JSON.')
        return jsonify({"message": "Invalid JSON"}), 400

    product_id = data.get('product_id')
    quantity = data.get('quantity')
    notes = data.get('notes')

    if not all([product_id, quantity]):
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted stock-out with missing product_id or quantity.')
        return jsonify({"message": "Missing product_id or quantity"}), 400

    if not isinstance(quantity, int) or quantity <= 0:
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted stock-out with invalid quantity: {quantity}.')
        return jsonify({"message": "Quantity must be a positive integer"}), 400

    product = Product.query.get(product_id)
    if not product:
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted stock-out for non-existent product_id: {product_id}.')
        return jsonify({"message": "Product not found"}), 404
    
    if product.quantity < quantity:
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted stock-out for product {product.name} (ID: {product.id}) with insufficient quantity. Requested: {quantity}, Available: {product.quantity}.')
        return jsonify({"message": "Not enough stock available"}), 400
    
    # Update product quantity
    product.quantity -= quantity

    # Create stock transaction record
    transaction = StockTransaction(
        product_id=product.id,
        user_id=current_user.id,
        transaction_type='out',
        quantity_changed=quantity,
        timestamp=datetime.utcnow(),
        notes=notes
    )

    try:
        db.session.add(transaction)
        db.session.commit()
        current_app.logger.info(f'User {current_user.username} (ID: {current_user.id}) performed stock-out for product {product.name} (ID: {product.id}), quantity: {quantity}. New quantity: {product.quantity}.')
        return jsonify({"message": f"Stock-out successful for product {product.name}", "new_quantity": product.quantity}), 200
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'User {current_user.username} (ID: {current_user.id}) failed stock-out for product {product.name} (ID: {product.id}), quantity: {quantity}. Error: {e}', exc_info=True)
        return jsonify({"message": "Error processing stock-out", "error": str(e)}), 500