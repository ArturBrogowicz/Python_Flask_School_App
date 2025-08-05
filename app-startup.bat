@echo off
setlocal

echo Tworzenie srodowiska wirtualnego...
py -m venv venv

if errorlevel 1 (
    echo Blad przy tworzeniu srodowiska wirtualnego.
    pause
    exit /b 1
)

echo Aktywacja srodowiska...
call venv\Scripts\activate.bat

echo Instalowanie wymaganych paczek...
pip install -r requirements.txt

if errorlevel 1 (
    echo Blad podczas instalacji paczek.
    pause
    exit /b 1
)

echo Srodowisko gotowe. Uruchamianie aplikacji Flask w nowym oknie...
set FLASK_APP=app.py
set FLASK_ENV=development
start "Flask App" cmd /k "flask run"

echo Czekanie na uruchomienie aplikacji...
timeout /t 5 > nul

echo Uruchamianie testow pytest...
pytest end-points-tests.py -s

pause
