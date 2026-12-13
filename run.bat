@echo off
title TeamForge Server
echo ==============================================
echo           TeamForge Web Application
echo ==============================================
echo.
echo 1. Checking dependencies...
pip install -r requirements.txt
echo.
echo 2. Applying database migrations...
python manage.py migrate
echo.
echo 3. Starting TeamForge on http://127.0.0.1:8000
echo    (Local Network access: http://0.0.0.0:8000)
echo.
echo Press Ctrl+C in this window to stop the server.
echo ==============================================
python manage.py runserver 0.0.0.0:8000
pause
