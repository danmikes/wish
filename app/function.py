import json
import os
from flask import Flask, current_app, redirect, url_for
from flask_assets import Environment
from webassets.bundle import Bundle
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from .util.logger import log
from .util.extension import AllowedExtension

csrf = CSRFProtect()
db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()
login_manager.login_view = 'user.user_login' # type: ignore

def config_app(app: Flask):
  db_path = os.path.join(app.instance_path, 'data.db')
  upload_path=os.path.join(app.instance_path, 'upload')

  os.makedirs(app.instance_path, exist_ok=True)

  app.config.update({
    'ADMIN_ID': 1,
    'ALLOWED_EXTENSIONS': AllowedExtension.as_set(),
    'MAIL_SERVER': os.environ.get('MAIL_SERVER'),
    'MAIL_PORT': int(os.environ.get('MAIL_PORT', 465)),
    'MAIL_USE_SSL': os.environ.get('MAIL_USE_SSL', '1') == '1',
    'MAIL_USERNAME': os.environ.get('MAIL_USERNAME'),
    'MAIL_PASSWORD': os.environ.get('MAIL_PASSWORD'),
    'MAIL_FROM': os.environ.get('MAIL_FROM'),
    'SECRET_KEY': os.environ.get('SECRET_KEY', 'dev-fallback-key'),
    'SESSION_COOKIE_HTTPONLY': True,
    'SESSION_COOKIE_SAMESITE': 'Lax',
    'SESSION_COOKIE_SECURE': os.environ.get('FLASK_ENV') == 'production',
    'SQLALCHEMY_DATABASE_URI': f'sqlite:///{db_path}?check_same_thread=False',
    'SQLALCHEMY_ENGINE_OPTIONS': {'connect_args': {'timeout': 60}},
    'SQLALCHEMY_TRACK_MODIFICATIONS': False,
    'UPLOAD_FOLDER': upload_path,
  })

  os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def initialise_extensions(app: Flask):
  csrf.init_app(app)
  db.init_app(app)
  login_manager.init_app(app)
  migrate.init_app(app, db)

def initialise_database(app: Flask):
  with app.app_context():
    from sqlalchemy import inspect
    inspector = inspect(db.engine)
    if not inspector.get_table_names():
      db.create_all()

def register_blueprints(app: Flask):
  from .blueprint import register_route
  register_route(app)

def build_assets(app: Flask):
  assets = Environment(app)
  scss = Bundle('style.css',
                'color.scss',
                filters='libsass',
                output='all.css',
                depends='*.scss')
  assets.register("asset_css", scss)
  scss.build()

def build_admin(app: Flask, db: SQLAlchemy):
  from .admin import init_admin
  init_admin(app, db)

def load_content(lang):
  file_path = os.path.join(current_app.root_path, 'content', f'{lang}.json')
  try:
    with open(file_path, 'r', encoding='utf-8') as f:
      return json.load(f)
  except FileNotFoundError:
    log.error(f'Content file not found: {file_path}')
    return {}

@login_manager.user_loader
def load_user(user_id):
  from .user.model import User
  return User.query.get(int(user_id))

@login_manager.unauthorized_handler
def unauthorized():
  return redirect(url_for('user.user_login'))
