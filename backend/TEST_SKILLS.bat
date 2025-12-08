@echo off
echo ========================================
echo TEST D'EXTRACTION DE COMPETENCES
echo ========================================
echo.

cd /d %~dp0
python test_skills_extraction.py

echo.
echo ========================================
echo Test termine!
echo ========================================
pause

