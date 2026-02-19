@echo off
cd /d "%~dp0"
echo Starting Django server with virtual environment...
echo.
call venv\Scripts\activate.bat
python manage.py runserver
pause


