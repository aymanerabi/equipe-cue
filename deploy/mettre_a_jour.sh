#!/bin/bash
# Mise à jour du site après un "git push" (console Bash PythonAnywhere) :
#   bash ~/equipe-cue/deploy/mettre_a_jour.sh
set -e
cd "$(dirname "$0")/.."
git pull
source .venv/bin/activate
pip install -q -r requirements.txt
python manage.py migrate --noinput
python manage.py collectstatic --noinput -v 0
touch "/var/www/$(whoami)_pythonanywhere_com_wsgi.py"
echo "Site mis à jour et rechargé."
