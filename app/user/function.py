from flask import flash, redirect, session, url_for
from flask_login import current_user, login_user
from urllib.parse import urlparse
from ..util.email import send_email
from ..util.flash import flash_errors
from ..util.token import make_token, read_token
from .. import db
from ..wish.model import Wish
from .model import User

def handle_login(form, request):
  if form.validate_on_submit():
    try:
      user = User.query.filter_by(username=form.username.data).first()
      if user and user.check_password(form.password.data):
        login_user(user)
        session['lang'] = user.lang
        flash('You logged-in', 'info')
        next = request.args.get('next')
        if not next or urlparse(next).netloc != '':
          next = url_for('wish.wishes')
        return redirect(next)
      else:
        flash('Invalid credentials', 'warning')
    except Exception:
      flash('Login error; retry', 'warning')

  flash_errors(form)
  return None

def handle_register(form):
  if form.validate_on_submit():
    if User.query.filter_by(username=form.username.data).first():
      flash('Username exists; choose another.', 'warning')
    else:
      new_user = User(username=form.username.data, password=form.password.data)
      try:
        db.session.add(new_user)
        db.session.commit()
        flash('You registered', 'info')
        return redirect(url_for('user.users'))
      except Exception as e:
        db.session.rollback()
        flash('Registration failed', 'warning')

  flash_errors(form)
  return None

def handle_remove(user):
  wishes_bought = Wish.query.filter_by(buyer_id=user.id).all()
  for wish in wishes_bought:
    wish.buyer_id = None

  db.session.delete(user)

  try:
    db.session.commit()
  except Exception as e:
    db.session.rollback()
    raise e

INVITE_MAX_AGE = 7 * 24 * 3600  # 7 days
RESET_MAX_AGE = 3600            # 1 hour

def handle_invite(form):
  if form.validate_on_submit():
    email = (form.email.data or '').lower()
    if User.query.filter_by(email=email).first():
      flash('That person already has an account.', 'warning')
    else:
      token = make_token({'email': email}, salt='invite')
      link = url_for('user.user_join', token=token, _external=True)
      sent = send_email(email, "You're invited to the wish app", f'Join here (valid 7 days): {link}')
      if sent:
        flash('Invite sent', 'info')
        return redirect(url_for('user.users'))
      flash('Email could not be sent; check the mail settings', 'warning')
  flash_errors(form)
  return None

def handle_join(form, email):
  if form.validate_on_submit():
    if User.query.filter_by(username=form.username.data).first():
      flash('Username exists; choose another.', 'warning')
    else:
      new_user = User(form.username.data, form.password.data, email=email)
      try:
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        flash('Welcome!', 'info')
        return redirect(url_for('wish.wishes'))
      except Exception:
        db.session.rollback()
        flash('Registration failed', 'warning')
  flash_errors(form)
  return None

def handle_forgot(form):
  if form.validate_on_submit():
    user = User.query.filter_by(email=(form.email.data or '').lower()).first()
    if user:
      token = make_token({'id': user.id, 'h': user.password_hash[-10:]}, salt='reset')
      link = url_for('user.user_reset', token=token, _external=True)
      send_email(user.email, 'Reset your password', f'Reset here (valid 1 hour): {link}')
    flash('If that email has an account, a reset link was sent.', 'info')
    return redirect(url_for('user.user_login'))
  flash_errors(form)
  return None

def user_from_reset_token(token):
  data = read_token(token, 'reset', RESET_MAX_AGE)
  if not data:
    return None
  user = db.session.get(User, data['id'])
  if not user or user.password_hash[-10:] != data['h']:
    return None
  return user

def handle_profile(form):
  if form.validate_on_submit():
    username = (form.username.data or '').strip()
    email = (form.email.data or '').lower()

    if not current_user.check_password(form.current_password.data or ''):
      flash('Current password is wrong', 'warning')
    elif User.query.filter(User.username == username, User.id != current_user.id).first():  # type: ignore
      flash('Username exists; choose another.', 'warning')
    elif User.query.filter(User.email == email, User.id != current_user.id).first():
      flash('Email is already in use.', 'warning')
    else:
      current_user.username = username
      current_user.email = email
      if form.password.data:
        current_user.set_password(form.password.data)
      try:
        db.session.commit()
        flash('Profile saved', 'info')
        return redirect(url_for('user.user_profile'))
      except Exception:
        db.session.rollback()
        flash('Saving failed', 'warning')

  flash_errors(form)
  return None
