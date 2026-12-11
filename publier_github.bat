@echo off
cd /d "%~dp0"
chcp 65001 >nul
where git >nul 2>nul || (echo Git n est pas installe : https://git-scm.com/download/win & pause & goto :eof)
if not exist .git git init -b main
git add .
git commit -m "ÉQUIPE CUE : boutique de billard Django (client + admin, catalogue, photos)"
git branch -M main
git remote remove origin 2>nul
git remote add origin https://github.com/aymanerabi/equipe-cue.git
git push -u origin main
echo.
echo Termine : https://github.com/aymanerabi/equipe-cue
pause
