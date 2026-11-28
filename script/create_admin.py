import getpass
import os
import sys

from sqlalchemy import text

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
sys.path.insert(0, project_root)

from app import create_app

print("Creating admin user...")

USERNAME = input("UserName: ")
PASSWORD = getpass.getpass("PassWord: ")

app = create_app()

with app.app_context():
  from app.function import db
  from app.user.model import User
  
  db.create_all()
  
  existing = User.query.filter_by(username=USERNAME).first()
  if existing:
    db.session.delete(existing)
    db.session.commit()
    print(f"Deleted existing user {USERNAME}")
  
  user_id_1 = db.session.get(User, 1)
  if user_id_1:
    old_name = user_id_1.username
    db.session.delete(user_id_1)
    db.session.commit()
    print(f"Deleted user with ID=1 ({old_name})")
  
  try:
    db.session.execute(text("DELETE FROM sqlite_sequence WHERE name='user'"))
    db.session.commit()
  except Exception as e:
    db.session.rollback()
    print(f"Could not reset ID counter: {e}")
  
  user = User(username=USERNAME, password=PASSWORD)
  db.session.add(user)
  db.session.commit()
  
  print("\n✅ Admin user created:")
  print(f"   Username: {USERNAME}")
  print(f"   ID: {user.id}")
