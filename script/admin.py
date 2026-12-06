import getpass
import os
import sys

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
sys.path.insert(0, project_root)

from app import create_app, db
from app.user.model import User


def ask_password():
  while True:
    password = getpass.getpass('PassWord: ')
    if not password:
      print('Password cannot be empty')
      continue
    if password == getpass.getpass('Repeat : '):
      return password
    print('Passwords differ, try again')


def main():
  print('Creating admin user...')
  username = input('UserName: ').strip()
  email = input('Email: ').strip().lower()
  password = ask_password()

  if not username or len(username) > 20:
    sys.exit('Username must be 1-20 characters')
  if '@' not in email:
    sys.exit('Enter a valid email')

  app = create_app()
  with app.app_context():
    db.create_all()
    admin_id = app.config.get('ADMIN_ID', 1)

    by_name = User.query.filter_by(username=username).first()
    by_id = db.session.get(User, admin_id)
    by_email = User.query.filter_by(email=email).first()

    if by_id and by_name and by_id.id != by_name.id:
      sys.exit(f'ID {admin_id} belongs to {by_id.username}, not {username}. Nothing changed.')
    if by_id and not by_name:
      sys.exit(f'ID {admin_id} belongs to {by_id.username}. Use that username to update it. Nothing changed.')
    if by_email and (not by_name or by_email.id != by_name.id):
      sys.exit(f'Email {email} belongs to {by_email.username}. Nothing changed.')

    try:
      if by_name:
        by_name.email = email
        by_name.set_password(password)
        user = by_name
        action = 'updated'
      else:
        user = User(username=username, password=password, email=email)
        user.id = admin_id
        db.session.add(user)
        action = 'created'
      db.session.commit()
    except Exception as e:
      db.session.rollback()
      sys.exit(f'Failed, nothing written: {e}')

    print(f'\nAdmin user {action}:')
    print(f'   Username: {user.username}')
    print(f'   Email:    {user.email}')
    print(f'   ID:       {user.id}')
    if user.id != admin_id:
      print(f'   Warning: ADMIN_ID is {admin_id}, so this user has no admin access')


if __name__ == '__main__':
  main()
