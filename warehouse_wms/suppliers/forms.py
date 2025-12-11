from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired, Length, Optional, Email, ValidationError
from warehouse_wms.models import Supplier

class SupplierForm(FlaskForm):
    name = StringField('Supplier Name', validators=[DataRequired(), Length(min=2, max=100)])
    contact_person = StringField('Contact Person', validators=[Optional(), Length(max=100)])
    email = StringField('Email', validators=[Optional(), Email()])
    phone = StringField('Phone', validators=[Optional(), Length(max=20)])
    address = StringField('Address', validators=[Optional(), Length(max=200)])
    submit = SubmitField('Submit Supplier')

    def validate_name(self, name):
        supplier = Supplier.query.filter_by(name=name.data).first()
        if supplier and supplier.id != self.original_supplier_id:
            raise ValidationError('This supplier name is already in use. Please choose a different one.')

    def validate_email(self, email):
        if email.data:
            supplier = Supplier.query.filter_by(email=email.data).first()
            if supplier and supplier.id != self.original_supplier_id:
                raise ValidationError('This email is already in use by another supplier. Please choose a different one.')

    def __init__(self, original_supplier_id=None, *args, **kwargs):
        super(SupplierForm, self).__init__(*args, **kwargs)
        self.original_supplier_id = original_supplier_id
