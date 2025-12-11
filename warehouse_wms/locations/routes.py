from flask import Blueprint, render_template, flash, redirect, url_for, request
from flask_login import login_required
from warehouse_wms.models import WarehouseLocation, Product
from warehouse_wms.utils import staff_required, admin_required
from warehouse_wms.extensions import db
from warehouse_wms.locations.forms import WarehouseLocationForm # Will create this next

locations_bp = Blueprint('locations', __name__, template_folder='templates')

@locations_bp.route("/")
@login_required
@staff_required
def index():
    locations = WarehouseLocation.query.order_by(WarehouseLocation.name).all()
    return render_template('locations/list.html', title='Warehouse Locations', locations=locations)

@locations_bp.route("/new", methods=['GET', 'POST'])
@login_required
@admin_required
def new_location():
    form = WarehouseLocationForm()
    if form.validate_on_submit():
        location = WarehouseLocation(name=form.name.data, description=form.description.data)
        db.session.add(location)
        db.session.commit()
        flash('Warehouse Location has been created!', 'success')
        return redirect(url_for('locations.index'))
    return render_template('locations/create_edit.html', title='New Location', form=form, is_edit=False)

@locations_bp.route("/<int:location_id>/edit", methods=['GET', 'POST'])
@login_required
@admin_required
def edit_location(location_id):
    location = WarehouseLocation.query.get_or_404(location_id)
    form = WarehouseLocationForm(original_location_id=location.id)
    if form.validate_on_submit():
        location.name = form.name.data
        location.description = form.description.data
        db.session.commit()
        flash('Warehouse Location has been updated!', 'success')
        return redirect(url_for('locations.index'))
    elif request.method == 'GET':
        form.name.data = location.name
        form.description.data = location.description
    return render_template('locations/create_edit.html', title='Edit Location', form=form, is_edit=True, location_id=location.id)

@locations_bp.route("/<int:location_id>/delete", methods=['POST'])
@login_required
@admin_required
def delete_location(location_id):
    location = WarehouseLocation.query.get_or_404(location_id)
    if location.products:
        flash('Cannot delete location with associated products. Reassign or delete products first.', 'danger')
        return redirect(url_for('locations.index'))
    db.session.delete(location)
    db.session.commit()
    flash('Warehouse Location has been deleted!', 'success')
    return redirect(url_for('locations.index'))

