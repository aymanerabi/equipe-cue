@echo off
cd /d "%~dp0"
call .venv\Scripts\activate.bat
python manage.py migrate
python manage.py import_catalogue
echo.
echo Catalogue importe ! Tu peux fermer cette fenetre.
timeout /t 10
