@echo off
echo ========================================
echo Redemarrage du Backend FastAPI
echo ========================================
echo.

REM Tuer tous les processus Python (uvicorn)
echo 1. Arret des processus Python existants...
taskkill /F /IM python.exe 2>nul
timeout /t 2 /nobreak >nul

echo 2. Demarrage du backend avec timeout etendu...
cd /d "%~dp0"
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 --timeout-keep-alive 300

pause

