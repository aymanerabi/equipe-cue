# Mettre ÉQUIPE CUE en ligne sur PythonAnywhere

## 1. Créer l'application web (onglet **Web**)
1. **Add a new web app** → Next → **Manual configuration** (pas « Django ») → **Python 3.12** (ou la plus récente) → Next.

## 2. Installer le projet (onglet **Consoles** → **Bash**)
```bash
git clone https://github.com/aymanerabi/equipe-cue.git
bash equipe-cue/deploy/setup_pythonanywhere.sh
```
Le script installe tout, crée la base, importe le catalogue et les photos, écrit le fichier WSGI
et te demande de créer le compte admin (choisis un vrai mot de passe).

## 3. Réglages de l'onglet **Web**
- **Virtualenv** : `/home/TON_NOM/equipe-cue/.venv`
- **Static files** :
  | URL | Directory |
  |---|---|
  | `/static/` | `/home/TON_NOM/equipe-cue/staticfiles` |
  | `/media/` | `/home/TON_NOM/equipe-cue/media` |
- **Force HTTPS** : activé
- Bouton vert **Reload**.

Site : `https://TON_NOM.pythonanywhere.com` · Admin : `/gestion/connexion/`

## Mettre à jour plus tard
Sur le PC : `publier_github.bat`. Puis dans une console Bash PythonAnywhere :
```bash
bash ~/equipe-cue/deploy/mettre_a_jour.sh
```

## Nom de domaine (plan payant)
Onglet Web → ajouter `www.equipecue.ma`, puis chez le registraire un **CNAME** `www` →
`webapp-XXXX.pythonanywhere.com` (valeur donnée par PythonAnywhere). Ajouter le domaine dans
`DJANGO_ALLOWED_HOSTS` et `DJANGO_CSRF_ORIGINS` du fichier `.env`, puis Reload.
