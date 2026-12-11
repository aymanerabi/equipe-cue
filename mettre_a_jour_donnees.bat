@echo off
cd /d "%~dp0"
call .venv\Scripts\activate.bat
python manage.py seed_demo
echo.
echo Termine ! Tu peux fermer cette fenetre.
timeout /t 8
