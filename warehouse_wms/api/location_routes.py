from flask import Blueprint, request, jsonify, current_app
from warehouse_wms.models import WarehouseLocation
from warehouse_wms.extensions import db
from warehouse_wms.utils import role_required
from flask_login import login_required, current_user

api_locations_bp = Blueprint('api_locations', __name__)

@api_locations_bp.route("/", methods=['GET'])
@login_required
@role_required("Staff") # Staff can view locations
def get_locations():
    locations = WarehouseLocation.query.all()
    locations_data = []
    for location in locations:
        locations_data.append({
            'id': location.id,
            'name': location.name,
            'description': location.description
        })
    current_app.logger.info(f'User {current_user.username} (ID: {current_user.id}) accessed location list API.')
    return jsonify(locations_data), 200

@api_locations_bp.route("/<int:location_id>", methods=['GET'])
@login_required
@role_required("Staff") # Staff can view a single location
def get_location(location_id):
    location = WarehouseLocation.query.get_or_404(location_id)
    current_app.logger.info(f'User {current_user.username} (ID: {current_user.id}) accessed location: {location.name} (ID: {location.id}) API.')
    return jsonify({
        'id': location.id,
        'name': location.name,
        'description': location.description
    }), 200

@api_locations_bp.route("/", methods=['POST'])
@login_required
@role_required("Admin") # Only Admin can add locations
def add_location():
    data = request.get_json()
    if not data:
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted to add location with invalid JSON.')
        return jsonify({"message": "Invalid JSON"}), 400

    name = data.get('name')
    description = data.get('description')

    if not name:
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted to add location with missing name.')
        return jsonify({"message": "Location name is required"}), 400
    
    if WarehouseLocation.query.filter_by(name=name).first():
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted to add location with existing name: {name}.')
        return jsonify({"message": "Location with this name already exists"}), 409

    new_location = WarehouseLocation(name=name, description=description)

    try:
        db.session.add(new_location)
        db.session.commit()
        current_app.logger.info(f'User {current_user.username} (ID: {current_user.id}) added location: {new_location.name} (ID: {new_location.id}).')
        return jsonify({"message": "Location added successfully", "location_id": new_location.id}), 201
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'User {current_user.username} (ID: {current_user.id}) failed to add location: {name}. Error: {e}', exc_info=True)
        return jsonify({"message": "Error adding location", "error": str(e)}), 500

@api_locations_bp.route("/<int:location_id>", methods=['PUT'])
@login_required
@role_required("Admin") # Only Admin can update locations
def update_location(location_id):
    location = WarehouseLocation.query.get_or_404(location_id)
    data = request.get_json()
    if not data:
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted to update location {location_id} with invalid JSON.')
        return jsonify({"message": "Invalid JSON"}), 400

    new_name = data.get('name', location.name)

    if new_name != location.name and WarehouseLocation.query.filter_by(name=new_name).first():
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted to update location {location_id} with existing name: {new_name}.')
        return jsonify({"message": "Location with this name already exists"}), 409

    location.name = new_name
    location.description = data.get('description', location.description)

    try:
        db.session.commit()
        current_app.logger.info(f'User {current_user.username} (ID: {current_user.id}) updated location: {location.name} (ID: {location.id}).')
        return jsonify({"message": f"Location {location_id} updated successfully"}), 200
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'User {current_user.username} (ID: {current_user.id}) failed to update location: {location.name} (ID: {location.id}). Error: {e}', exc_info=True)
        return jsonify({"message": "Error updating location", "error": str(e)}), 500

@api_locations_bp.route("/<int:location_id>", methods=['DELETE'])
@login_required
@role_required("Admin") # Only Admin can delete locations
def delete_location(location_id):
    location = WarehouseLocation.query.get_or_404(location_id)
    
    # Check if there are any products associated with this location
    if location.products:
        current_app.logger.warning(f'User {current_user.username} (ID: {current_user.id}) attempted to delete location {location.name} (ID: {location.id}) with associated products.')
        return jsonify({"message": "Cannot delete location with associated products. Please reassign or delete products first."}), 400

    try:
        db.session.delete(location)
        db.session.commit()
        current_app.logger.info(f'User {current_user.username} (ID: {current_user.id}) deleted location: {location.name} (ID: {location.id}).')
        return jsonify({"message": f"Location {location_id} deleted successfully"}), 200
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'User {current_user.username} (ID: {current_user.id}) failed to delete location: {location.name} (ID: {location.id}). Error: {e}', exc_info=True)
        return jsonify({"message": "Error deleting location", "error": str(e)}), 500