#!/bin/bash
# Installation d'ÉQUIPE CUE sur PythonAnywhere.
# Usage (dans une console Bash PythonAnywhere) :
#   git clone https://github.com/aymanerabi/equipe-cue.git && bash equipe-cue/deploy/setup_pythonanywhere.sh
set -e
cd "$(dirname "$0")/.."
PROJECT="$(pwd)"
U="$(whoami)"
DOMAIN="$U.pythonanywhere.com"
WSGI="/var/www/${U}_pythonanywhere_com_wsgi.py"

echo "==> 1/6 Environnement Python"
PY=$(command -v python3.12 || command -v python3.11 || command -v python3.10 || command -v python3)
[ -d .venv ] || "$PY" -m venv .venv
source .venv/bin/activate
pip install -q --upgrade pip
pip install -q -r requirements.txt

echo "==> 2/6 Fichier .env (secrets de production)"
if [ ! -f .env ]; then
  SECRET=$(python -c "import secrets; print(secrets.token_urlsafe(50))")
  cat > .env <<ENV
DJANGO_SECRET_KEY=$SECRET
DJANGO_DEBUG=0
DJANGO_ALLOWED_HOSTS=$DOMAIN
DJANGO_CSRF_ORIGINS=https://$DOMAIN
ENV
  chmod 600 .env
fi

echo "==> 3/6 Base de données"
python manage.py migrate --noinput
python manage.py collectstatic --noinput -v 0

echo "==> 4/6 Catalogue (catégories, tables, 66 articles du client, photos)"
python manage.py seed_demo --sans-admin
python manage.py import_catalogue --masquer-demo
python manage.py photos_vitrine

echo "==> 5/6 Fichier WSGI"
if [ -f "$WSGI" ]; then
  cat > "$WSGI" <<PYEOF
import os, sys
path = "$PROJECT"
if path not in sys.path:
    sys.path.insert(0, path)
os.environ["DJANGO_SETTINGS_MODULE"] = "equipecue.settings"
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
PYEOF
  echo "    $WSGI mis à jour."
else
  echo "    !! Crée d'abord l'application web (onglet Web), puis relance ce script."
fi

echo "==> 6/6 Compte administrateur"
if ! python manage.py shell -c "from django.contrib.auth.models import User; import sys; sys.exit(0 if User.objects.filter(is_superuser=True).exists() else 1)"; then
  echo "Choisis le nom d'utilisateur et un mot de passe solide pour l'admin :"
  python manage.py createsuperuser
fi

cat <<TXT

===========================================================
 Terminé. Dans l'onglet Web de PythonAnywhere, vérifie :
   Virtualenv : $PROJECT/.venv
   Static files :
     URL /static/  ->  $PROJECT/staticfiles
     URL /media/   ->  $PROJECT/media
 Puis clique sur le bouton vert « Reload $DOMAIN ».
 Site  : https://$DOMAIN
 Admin : https://$DOMAIN/gestion/connexion/
===========================================================
TXT
