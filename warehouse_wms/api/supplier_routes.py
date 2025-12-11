from flask import Blueprint, request, jsonify, current_app
from warehouse_wms.models import Supplier
from warehouse_wms.extensions import db
from warehouse_wms.utils import role_required
from flask_login import login_required

api_suppliers_bp = Blueprint('api_suppliers', __name__)

@api_suppliers_bp.route("/", methods=['GET'])
@login_required
@role_required("Staff") # Staff can view suppliers
def get_suppliers():
    suppliers = Supplier.query.all()
    suppliers_data = []
    for supplier in suppliers:
        suppliers_data.append({
            'id': supplier.id,
            'name': supplier.name,
            'contact_person': supplier.contact_person,
            'email': supplier.email,
            'phone': supplier.phone,
            'address': supplier.address
        })
    current_app.logger.info(f'User {current_user.username} (ID: {current_user.id}) accessed supplier list API.')
    return jsonify(suppliers_data), 200

@api_suppliers_bp.route("/<int:supplier_id>", methods=['GET'])
@login_required
@role_required("Staff") # Staff can view a single supplier
def get_supplier(supplier_id):
    supplier = Supplier.query.get_or_404(supplier_id)
    current_app.logger.info(f'User {current_user.username} (ID: {current_user.id}) accessed supplier: {supplier.name} (ID: {supplier.id}) API.')
    return jsonify({
        'id': supplier.id,
        'name': supplier.name,
        'contact_person': supplier.contact_person,
        'email': supplier.email,
        'phone': supplier.phone,
        'address': supplier.address
    }), 200

@api_suppliers_bp.route("/", methods=['POST'])
@login_required
@role_required("Admin") # Only Admin can add suppliers
def add_supplier():
    data = request.get_json()
    if not data:
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted to add supplier with invalid JSON.')
        return jsonify({"message": "Invalid JSON"}), 400

    name = data.get('name')
    contact_person = data.get('contact_person')
    email = data.get('email')
    phone = data.get('phone')
    address = data.get('address')

    if not name:
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted to add supplier with missing name.')
        return jsonify({"message": "Supplier name is required"}), 400
    
    if Supplier.query.filter_by(name=name).first():
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted to add supplier with existing name: {name}.')
        return jsonify({"message": "Supplier with this name already exists"}), 409
    if email and Supplier.query.filter_by(email=email).first():
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted to add supplier with existing email: {email}.')
        return jsonify({"message": "Supplier with this email already exists"}), 409


    new_supplier = Supplier(
        name=name,
        contact_person=contact_person,
        email=email,
        phone=phone,
        address=address
    )

    try:
        db.session.add(new_supplier)
        db.session.commit()
        current_app.logger.info(f'User {current_user.username} (ID: {current_user.id}) added supplier: {new_supplier.name} (ID: {new_supplier.id}).')
        return jsonify({"message": "Supplier added successfully", "supplier_id": new_supplier.id}), 201
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'User {current_user.username} (ID: {current_user.id}) failed to add supplier: {name}. Error: {e}', exc_info=True)
        return jsonify({"message": "Error adding supplier", "error": str(e)}), 500

@api_suppliers_bp.route("/<int:supplier_id>", methods=['PUT'])
@login_required
@role_required("Admin") # Only Admin can update suppliers
def update_supplier(supplier_id):
    supplier = Supplier.query.get_or_404(supplier_id)
    data = request.get_json()
    if not data:
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted to update supplier {supplier_id} with invalid JSON.')
        return jsonify({"message": "Invalid JSON"}), 400

    new_name = data.get('name', supplier.name)
    new_email = data.get('email', supplier.email)

    if new_name != supplier.name and Supplier.query.filter_by(name=new_name).first():
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted to update supplier {supplier_id} with existing name: {new_name}.')
        return jsonify({"message": "Supplier with this name already exists"}), 409
    if new_email and new_email != supplier.email and Supplier.query.filter_by(email=new_email).first():
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted to update supplier {supplier_id} with existing email: {new_email}.')
        return jsonify({"message": "Supplier with this email already exists"}), 409

    supplier.name = new_name
    supplier.contact_person = data.get('contact_person', supplier.contact_person)
    supplier.email = new_email
    supplier.phone = data.get('phone', supplier.phone)
    supplier.address = data.get('address', supplier.address)

    try:
        db.session.commit()
        current_app.logger.info(f'User {current_user.username} (ID: {current_user.id}) updated supplier: {supplier.name} (ID: {supplier.id}).')
        return jsonify({"message": f"Supplier {supplier_id} updated successfully"}), 200
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'User {current_user.username} (ID: {current_user.id}) failed to update supplier: {supplier.name} (ID: {supplier.id}). Error: {e}', exc_info=True)
        return jsonify({"message": "Error updating supplier", "error": str(e)}), 500

@api_suppliers_bp.route("/<int:supplier_id>", methods=['DELETE'])
@login_required
@role_required("Admin") # Only Admin can delete suppliers
def delete_supplier(supplier_id):
    supplier = Supplier.query.get_or_404(supplier_id)
    
    # Check if there are any products associated with this supplier
    if supplier.products:
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted to delete supplier {supplier.name} (ID: {supplier.id}) with associated products.')
        return jsonify({"message": "Cannot delete supplier with associated products. Please reassign or delete products first."}), 400

    try:
        db.session.delete(supplier)
        db.session.commit()
        current_app.logger.info(f'User {current_user.username} (ID: {current_user.id}) deleted supplier: {supplier.name} (ID: {supplier.id}).')
        return jsonify({"message": f"Supplier {supplier_id} deleted successfully"}), 200
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'User {current_user.username} (ID: {current_user.id}) failed to delete supplier: {supplier.name} (ID: {supplier.id}). Error: {e}', exc_info=True)
        return jsonify({"message": "Error deleting supplier", "error": str(e)}), 500