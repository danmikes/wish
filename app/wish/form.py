from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed
from wtforms import DecimalField, FileField, HiddenField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, NumberRange, Optional, StopValidation, URL
from ..util.field_length import FieldLength, length_max

IMAGE_ONLY = 'Images only'

def stop_on_parse_error(form, field):
  if field.process_errors:
    raise StopValidation

class WishForm(FlaskForm):
  id = HiddenField('ID')
  description = TextAreaField('Description', validators=[
      DataRequired(),
      Length(max=FieldLength.MEDIUM.value, message=length_max(FieldLength.MEDIUM))
    ])
  price = DecimalField('Price', places=None, validators=[
    Optional(),
    stop_on_parse_error,
    NumberRange(min=0, message='Price must be 0 or more')
  ])
  url = StringField('Link', validators=[
      Optional(),
      URL(message="Enter valid URL")
    ])
  image = FileField('Image', validators=[
      Optional(),
      FileAllowed(['gif', 'jpg', 'jpeg', 'png'
    ],
    message=IMAGE_ONLY)])
  submit = SubmitField('Save')
  marked_for_deletion = HiddenField('Marked for Deletion', default='false')
