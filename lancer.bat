@echo off
cd /d "%~dp0"
chcp 65001 >nul
set "PY=python"
where py >nul 2>nul && set "PY=py"
if not exist .venv\Scripts\python.exe (
  echo [1/4] Creation de l'environnement virtuel...
  %PY% -m venv .venv || goto :nopython
)
call .venv\Scripts\activate.bat
echo [2/4] Installation de Django et Pillow...
python -m pip install -q -r requirements.txt || goto :err
echo [3/4] Base de donnees + donnees de demo...
python manage.py migrate || goto :err
python manage.py seed_demo
echo [4/4] Lancement du site sur http://127.0.0.1:8000/  (admin / admin12345)
start "" cmd /c "timeout /t 4 >nul & start http://127.0.0.1:8000/"
python manage.py runserver 127.0.0.1:8000
goto :eof
:nopython
echo Python est introuvable. Installe-le depuis python.org en cochant "Add python.exe to PATH".
pause
goto :eof
:err
echo Une erreur est survenue.
pause
