#!/bin/bash
# Run PythonAnywhere, from Bash console.
{
  set -e
  cd ~/wish

  git fetch
  git reset --hard origin/main

  cp instance/data.db instance/data.db.bak
  .venv/bin/flask --app wsgi db upgrade

  touch /var/www/dmikes_eu_pythonanywhere_com_wsgi.py
  echo "✅ Deployed"
  exit
}
