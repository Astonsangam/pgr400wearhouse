from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired, Length, ValidationError
from warehouse_wms.models import WarehouseLocation

class WarehouseLocationForm(FlaskForm):
    name = StringField('Location Name (e.g., A1-B3-C4)', validators=[DataRequired(), Length(min=2, max=50)])
    description = StringField('Description', validators=[Optional(), Length(max=200)])
    submit = SubmitField('Submit Location')

    def validate_name(self, name):
        location = WarehouseLocation.query.filter_by(name=name.data).first()
        if location and location.id != self.original_location_id:
            raise ValidationError('This location name is already in use. Please choose a different one.')

    def __init__(self, original_location_id=None, *args, **kwargs):
        super(WarehouseLocationForm, self).__init__(*args, **kwargs)
        self.original_location_id = original_location_id
