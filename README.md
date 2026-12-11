# ÉQUIPE CUE — Boutique de billard (Django)

Site e-commerce avec **espace client** et **espace administrateur**.

## Fonctionnalités
**Côté client**
- Accueil : hero, « Nos produits », « Nos catégories », « Nos marques »
- Catalogue avec recherche, filtres (catégorie, marque) et tri par prix
- Fiche produit (image, prix, promo, stock) + bouton « Commander via WhatsApp »
- Inscription / connexion, panier, commande (paiement à la livraison), « Mes commandes »

**Jeux** : chaque article a un type — Snooker, Pool américain, Pool anglais (Blackball) ou Tous les jeux (gants, craie…). Filtres par jeu sur la boutique.

**Catégories de démo** : Cannes, Procédés (tips), Gants, Craies, Étuis, Rallonges, Billes, Supports de craie, Vêtements, Accessoires.

**Côté admin** (`/gestion/`, réservé aux comptes `is_staff`)
- Tableau de bord : stats, chiffre d'affaires, dernières commandes
- Articles : ajouter / modifier / supprimer avec **nom, texte, prix, ancien prix, stock, type de jeu**
- **Image principale + galerie de plusieurs images**, chacune avec son texte (légende), suppression d'image
- Catégories (avec image) et marques (avec logo)
- Commandes : filtre par statut, détail, changement de statut
- Liste des clients inscrits

## Installation
```bash
python -m venv venv
venv\Scripts\activate          # Windows  (Linux/Mac : source venv/bin/activate)
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo     # crée admin / admin12345 + données de démo
python manage.py runserver
```
- Site : http://127.0.0.1:8000/
- Espace admin : connectez-vous avec `admin` / `admin12345`, vous êtes redirigé vers `/gestion/`
- Admin Django brut (secours) : `/django-admin/`

Pour créer un autre admin : `python manage.py createsuperuser`.
Pour un site sans données de démo : sautez `seed_demo` et utilisez `createsuperuser`.

## Base de données
SQLite par défaut (fichier `db.sqlite3`). Pour MySQL :
```bash
pip install mysqlclient
set DB_ENGINE=mysql& set DB_NAME=equipe_cue& set DB_USER=root& set DB_PASSWORD=...   # Windows
python manage.py migrate
```

## À personnaliser
Dans `equipecue/settings.py` :
- `WHATSAPP_NUMBER` (ex. `212612345678`) et `WHATSAPP_DISPLAY`
- `SITE_NAME`, `SITE_TAGLINE`, `CONTACT_EMAIL`

## Mise en production (résumé)
```bash
export DJANGO_DEBUG=0 DJANGO_SECRET_KEY="une-longue-cle" DJANGO_ALLOWED_HOSTS="equipecue.ma"
python manage.py collectstatic
gunicorn equipecue.wsgi
```
Servir `/static/` et `/media/` via Nginx (ou WhiteNoise pour les statiques).
