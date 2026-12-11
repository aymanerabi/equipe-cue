@echo off
cd /d "%~dp0"
call .venv\Scripts\activate.bat
python manage.py photos_vitrine
echo.
echo Photos ajoutees ! Tu peux fermer cette fenetre.
timeout /t 8
