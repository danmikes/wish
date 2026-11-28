#!/bin/bash

USER="dmikes"
HOST="ssh.eu.pythonanywhere.com"
REMOTE_DIR="~/wish/"
WSGI_FILE="/var/www/dmikes_eu_pythonanywhere_com_wsgi.py"
LOCAL_DIR="./"

exclude_patterns=(
  'instance/'
  'node_modules/'
  '__pycache__'
  '.DS_Store'
  # '.env'
  '.git'
  '.venv/'
  '.vscode/'
  '*.log'
  '*.pyc'
  '*.sqlite3'
  '*.tmp'
)

rsync_cmd=("rsync" "-avz")
for pattern in "${exclude_patterns[@]}"; do
    rsync_cmd+=("--exclude=$pattern")
done

rsync_cmd+=("$LOCAL_DIR" "${USER}@${HOST}:${REMOTE_DIR}")

echo "🔄 Syncing files to PythonAnywhere ..."
"${rsync_cmd[@]}"

echo "🚀 Reloading web application ..."
ssh "${USER}@${HOST}" "touch ${WSGI_FILE}"

echo "✅ Deployment completed successfully!"
