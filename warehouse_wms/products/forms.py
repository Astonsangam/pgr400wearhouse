from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, FloatField, SubmitField, DateField
from wtforms.validators import DataRequired, Length, NumberRange, Optional, ValidationError
from wtforms_sqlalchemy.fields import QuerySelectField
from warehouse_wms.models import Supplier, WarehouseLocation, Product

def get_suppliers():
    return Supplier.query.order_by(Supplier.name).all()

def get_locations():
    return WarehouseLocation.query.order_by(WarehouseLocation.name).all()

class ProductForm(FlaskForm):
    name = StringField('Product Name', validators=[DataRequired(), Length(min=2, max=100)])
    category = StringField('Category', validators=[Optional(), Length(max=50)])
    sku = StringField('SKU', validators=[DataRequired(), Length(min=2, max=50)])
    quantity = IntegerField('Quantity', validators=[DataRequired(), NumberRange(min=0)])
    price = FloatField('Price', validators=[Optional(), NumberRange(min=0)])
    reorder_threshold = IntegerField('Reorder Threshold', validators=[DataRequired(), NumberRange(min=0)], default=10)
    expiry_date = DateField('Expiry Date', format='%Y-%m-%d', validators=[Optional()])
    barcode_data = StringField('Barcode Data (e.g. SKU, GTIN)', validators=[Optional(), Length(max=100)])
    supplier = QuerySelectField('Supplier', query_factory=get_suppliers, allow_blank=True, get_label='name', validators=[DataRequired()])
    location = QuerySelectField('Location', query_factory=get_locations, allow_blank=True, get_label='name', validators=[DataRequired()])
    submit = SubmitField('Submit Product')

    def validate_sku(self, sku):
        product = Product.query.filter_by(sku=sku.data).first()
        if product and product.id != self.original_product_id: # Check for uniqueness excluding current product if editing
            raise ValidationError('This SKU is already in use. Please choose a different one.')

    def __init__(self, original_product_id=None, *args, **kwargs):
        super(ProductForm, self).__init__(*args, **kwargs)
        self.original_product_id = original_product_id

