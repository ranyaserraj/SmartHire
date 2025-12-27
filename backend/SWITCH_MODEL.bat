@echo off
echo ========================================
echo Changement de Modele Ollama
echo ========================================
echo.
echo Modeles disponibles:
echo   1. llama3.2 (2 GB - Rapide)
echo   2. gemma:2b (1.4 GB - Tres rapide)
echo   3. phi3:mini (2.3 GB - Bon en code)
echo.

set /p choice="Choisissez (1/2/3): "

if "%choice%"=="1" (
    echo.
    echo Telechargement de llama3.2...
    docker exec -it ollama ollama pull llama3.2
    echo LOCAL_AI_MODEL=llama3.2 >> .env
    echo.
    echo ✅ llama3.2 installe
)

if "%choice%"=="2" (
    echo.
    echo Telechargement de gemma:2b...
    docker exec -it ollama ollama pull gemma:2b
    echo LOCAL_AI_MODEL=gemma:2b >> .env
    echo.
    echo ✅ gemma:2b installe
)

if "%choice%"=="3" (
    echo.
    echo Telechargement de phi3:mini...
    docker exec -it ollama ollama pull phi3:mini
    echo LOCAL_AI_MODEL=phi3:mini >> .env
    echo.
    echo ✅ phi3:mini installe
)

echo.
echo ========================================
echo Modeles installes:
docker exec -it ollama ollama list
echo ========================================
echo.
echo ⚠️  N'oubliez pas de redemarrer le backend !
echo.
pause

