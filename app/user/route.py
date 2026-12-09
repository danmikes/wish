from flask import Blueprint, flash, jsonify, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required, logout_user
from .form import LoginForm, RegistrationForm, InviteForm, ForgotForm, ResetForm, ProfileForm
from .model import User
from .function import (
  handle_login, handle_profile,
  handle_invite, handle_join, handle_forgot,
  user_from_reset_token, INVITE_MAX_AGE,
)
from .. import db
from ..util.flash import flash_errors
from ..util.token import read_token
from ..util.logger import log

user = Blueprint('user', __name__, url_prefix='/user', static_folder='static', template_folder='template')

@user.route('/all', methods=['GET'])
@login_required
def users():
  users_they = User.query.all()
  users_sorted = sorted(users_they, key=lambda user: user.username)
  return render_template('view.htm', users_they=users_sorted, page='view')

@user.route('/login', methods=['GET', 'POST'])
def user_login():
  if current_user.is_authenticated:
    return redirect(url_for('wish.wishes'))

  form = LoginForm()
  result = handle_login(form, request)
  if result:
    return result
  return render_template('login.htm', form=form, page='login')

@user.route('/logout', methods=['GET'])
@login_required
def user_logout():
  logout_user()
  session.pop('lang', None)
  flash('You logged-out', 'info')
  return redirect(url_for('user.user_login'))

@user.route('/all/json', methods=['GET'])
@login_required
def users_json():
  users = User.query.all()
  user_list = [user.to_dict() for user in users]
  return jsonify(user_list)

@user.route('/invite', methods=['GET', 'POST'])
@login_required
def user_invite():
  form = InviteForm()
  result = handle_invite(form)
  if result:
    return result
  return render_template('user.htm', form=form, title='Invite a member', page='invite')

@user.route('/join/<token>', methods=['GET', 'POST'])
def user_join(token):
  data = read_token(token, 'invite', INVITE_MAX_AGE)
  if not data or User.query.filter_by(email=data['email']).first():
    flash('Invite link is invalid or expired.', 'warning')
    return redirect(url_for('user.user_login'))
  form = RegistrationForm()
  result = handle_join(form, data['email'])
  if result:
    return result
  return render_template('user.htm', form=form, title='Join', page='join')

@user.route('/forgot', methods=['GET', 'POST'])
def user_forgot():
  if current_user.is_authenticated:
    return redirect(url_for('wish.wishes'))
  form = ForgotForm()
  result = handle_forgot(form)
  if result:
    return result
  return render_template('user.htm', form=form, title='Forgot password', page='forgot')

@user.route('/reset/<token>', methods=['GET', 'POST'])
def user_reset(token):
  target = user_from_reset_token(token)
  if not target:
    flash('Reset link is invalid or expired.', 'warning')
    return redirect(url_for('user.user_forgot'))
  form = ResetForm()
  if form.validate_on_submit():
    target.set_password(form.password.data)
    db.session.commit()
    flash('Password updated. Please log in.', 'info')
    return redirect(url_for('user.user_login'))
  flash_errors(form)
  return render_template('user.htm', form=form, title='Reset password', page='reset')

@user.route('/profile', methods=['GET', 'POST'])
@login_required
def user_profile():
  form = ProfileForm(obj=current_user._get_current_object())
  result = handle_profile(form)
  if result:
    return result
  return render_template('user.htm', form=form, title='Profile', page='profile')
