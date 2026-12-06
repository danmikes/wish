import smtplib
import ssl
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from flask import current_app
from .logger import log

def send_email(to, subject, body):
  cfg = current_app.config
  server = cfg.get('MAIL_SERVER')

  if not server:
    log.info('EMAIL to %s | %s\n%s', to, subject, body)
    return True

  sender = cfg.get('MAIL_FROM') or cfg['MAIL_USERNAME']

  msg = EmailMessage()
  msg['To'] = to
  msg['From'] = sender
  msg['Subject'] = subject
  msg['Date'] = formatdate(localtime=True)
  msg['Message-ID'] = make_msgid(domain=sender.split('@')[-1])
  msg.set_content(body)

  port = cfg.get('MAIL_PORT', 465)
  context = ssl.create_default_context()

  try:
    if cfg.get('MAIL_USE_SSL', True):
      with smtplib.SMTP_SSL(server, port, context=context, timeout=15) as s:
        s.login(cfg['MAIL_USERNAME'], cfg['MAIL_PASSWORD'])
        s.send_message(msg)
    else:
      with smtplib.SMTP(server, port, timeout=15) as s:
        s.starttls(context=context)
        s.login(cfg['MAIL_USERNAME'], cfg['MAIL_PASSWORD'])
        s.send_message(msg)
    return True
  except Exception as e:
    log.error('Email to %s failed: %s', to, e)
    return False
