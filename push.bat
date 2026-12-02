@echo off
cd /d "%~dp0"

where git >nul 2>nul
if errorlevel 1 (
  echo Git yuklu degil. https://git-scm.com adresinden kurun, sonra tekrar calistirin.
  pause
  exit /b 1
)

if not exist ".git" (
  git init
  git branch -M main
  git remote add origin https://github.com/enesboz-9/tcdd.git
)

git config user.name >nul 2>nul
if not errorlevel 1 goto hasname
set /p GNAME=Git icin adinizi yazin: 
git config user.name "%GNAME%"
:hasname

git config user.email >nul 2>nul
if not errorlevel 1 goto hasmail
set /p GMAIL=GitHub e-posta adresinizi yazin: 
git config user.email "%GMAIL%"
:hasmail

git add -A
git commit -m "TCDD izleyici guncelleme"
git pull --rebase origin main --allow-unrelated-histories 2>nul
git push -u origin main
if errorlevel 1 (
  echo.
  echo Push basarisiz. Yukaridaki hata mesajini kontrol edin.
) else (
  echo.
  echo Tamam: dosyalar GitHub'a yuklendi.
)
pause
