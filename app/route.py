import hmac
import os
import shutil
import subprocess
from flask import Blueprint, redirect, render_template, request, session, url_for
from flask_login import current_user
from flask_migrate import upgrade
from git import Repo

base = Blueprint('base', __name__, static_folder='static', template_folder='template')

@base.route('/', methods=['GET'])
def index():
  if current_user.is_authenticated:
    return redirect(url_for('wish.wishes'))
  else:
    return redirect(url_for('user.user_login'))

# default = color
@base.route('/toggle_theme/<theme>', methods=['GET'])
def toggle_theme(theme):
  session['theme'] = theme
  return redirect(url_for('base.index'))

# default = medium
@base.route('/toggle_font/<font>', methods=['GET'])
def toggle_font(font):
  session['font'] = font
  return redirect(url_for('base.index'))

# default = english
@base.route('/toggle_lang/<lang>', methods=['GET'])
def toggle_lang(lang):
  session['lang'] = lang
  return redirect(url_for('base.index'))

@base.route('/health', methods=['GET'])
def health():
  return {'status': 'healthy'}, 200

@base.route('/update', methods=['GET'])
def update():
  auth_header = request.headers.get('Authorisation', '')
  token = auth_header.removeprefix('Bearer ').strip()
  token_expect = os.environ.get('DEPLOY_TOKEN')

  if not token_expect or not hmac.compare_digest(token, token_expect):
    return 'Invalid token', 401

  work_dir = os.environ['WORK_DIR']

  repo = Repo(work_dir)
  repo.remotes.origin.fetch()
  repo.git.reset('--hard', 'origin/main')

  db_path = os.path.join(work_dir, 'instance', 'data.db')
  if os.path.exists(db_path):
    shutil.copy2(db_path, db_path + '.bak')

  flask_bin = os.path.join(work_dir, '.venv', 'bin', 'flask')
  result = subprocess.run(
    [flask_bin, '--app', 'wsgi', 'db', 'upgrade'],
    cwd=work_dir, capture_output=True, text=True, timeout=120,
  )
  if result.returncode != 0:
    return f'Migration failed:\n{result.stderr[-2000:]}', 500

  os.utime(os.environ['WSGI_PATH'])
  return 'App updated', 200
