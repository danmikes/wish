from flask import current_app
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature

def _serializer():
  return URLSafeTimedSerializer(current_app.config['SECRET_KEY'])

def make_token(data, salt):
  return _serializer().dumps(data, salt=salt)

def read_token(token, salt, max_age):
  try:
    return _serializer().loads(token, salt=salt, max_age=max_age)
  except (SignatureExpired, BadSignature):
    return None
