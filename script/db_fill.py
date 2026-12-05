import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app import create_app, db
from app.user.model import User
from app.wish.model import Wish
from app.util.logger import log
from script.db_data import USER_DATA, WISH_DATA


def seed(user_data, wish_data):
  users = {d['username']: User(d['username'], d['password']) for d in user_data}

  wishes = []
  for d in wish_data:
    owner = users.get(d['owner'])
    if owner is None:
      raise ValueError(f"User {d['owner']} absent")
    fields = {k: v for k, v in d.items() if k != 'owner'}
    wishes.append(Wish(owner=owner, **fields))

  db.session.add_all([*users.values(), *wishes])
  db.session.commit()
  log.info(f'Created {len(users)} users and {len(wishes)} wishes')


def main():
  app = create_app()
  with app.app_context():
    try:
      seed(USER_DATA, WISH_DATA)
    except Exception as e:
      db.session.rollback()
      log.error(f'Seeding failed, nothing written: {e}')
      raise


if __name__ == '__main__':
  main()
