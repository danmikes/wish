import os
import secrets
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app import create_app, db
from app.user.model import User
from app.wish.model import Wish
from app.util.logger import log
from script.db_data import USER_DATA, WISH_DATA

def seed(user_data, wish_data):
  users = {}
  created = []

  for d in user_data:
    existing = User.query.filter_by(username=d['username']).first()
    if existing:
      log.info(f"User {d['username']} exists, skipped")
      users[d['username']] = existing
      continue

    password = d.get('password') or secrets.token_urlsafe(9)
    user = User(d['username'], password, email=d['email'])
    users[d['username']] = user
    created.append((d['username'], d['email'], password))

  wishes = []
  for d in wish_data:
    owner = users.get(d['owner'])
    if owner is None:
      raise ValueError(f"User {d['owner']} absent")
    fields = {k: v for k, v in d.items() if k != 'owner'}
    wishes.append(Wish(owner=owner, **fields))

  db.session.add_all([*(u for u in users.values() if u.id is None), *wishes])
  db.session.commit()
  log.info(f'Created {len(created)} users and {len(wishes)} wishes')
  return created

def main():
  app = create_app()
  with app.app_context():
    try:
      created = seed(USER_DATA, WISH_DATA)
    except Exception as e:
      db.session.rollback()
      log.error(f'Seeding failed, nothing written: {e}')
      raise

  if created:
    print('\nNew users (passwords shown only now):')
    for username, email, password in created:
      print(f'  {username:<10} {email:<28} {password}')

if __name__ == '__main__':
  main()
