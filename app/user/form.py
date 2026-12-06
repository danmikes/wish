from flask_wtf import FlaskForm
from wtforms import PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional
from ..util.field_length import FieldLength, length_max

common_validators = [
  DataRequired(),
  Length(min=FieldLength.MINI.value, max=FieldLength.SMALL.value, message=length_max(FieldLength.SMALL))
]

class LoginForm(FlaskForm):
  username = StringField('Username', validators=common_validators)
  password = PasswordField('Password', validators=common_validators)
  submit = SubmitField('Log-In')

class RegistrationForm(FlaskForm):
  username = StringField('Username', validators=common_validators)
  password = PasswordField('Password', validators=common_validators)
  confirm_password = PasswordField('Confirm Password', validators=[
    *common_validators,
    EqualTo('password'),
  ])
  submit = SubmitField('Register')

class InviteForm(FlaskForm):
  email = StringField('Email', validators=[DataRequired(), Email()])
  submit = SubmitField('Send invite')

class ForgotForm(FlaskForm):
  email = StringField('Email', validators=[DataRequired(), Email()])
  submit = SubmitField('Send reset link')

class ResetForm(FlaskForm):
  password = PasswordField('New password', validators=common_validators)
  confirm_password = PasswordField('Confirm password', validators=[
    *common_validators,
    EqualTo('password'),
  ])
  submit = SubmitField('Reset password')

class ProfileForm(FlaskForm):
  username = StringField('Username', validators=common_validators)
  email = StringField('Email', validators=[DataRequired(), Email()])
  password = PasswordField('New password (leave blank to keep)', validators=[
    Optional(),
    Length(min=FieldLength.MINI.value, max=FieldLength.SMALL.value, message=length_max(FieldLength.SMALL)),
  ])
  confirm_password = PasswordField('Confirm new password', validators=[EqualTo('password')])
  current_password = PasswordField('Current password (required to save)', validators=[DataRequired()])
  submit = SubmitField('Save')
