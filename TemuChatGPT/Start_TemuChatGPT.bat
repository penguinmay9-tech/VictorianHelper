@echo off
setlocal
title TemuChatGPT Launcher

cd /d "%~dp0"

echo ========================================
echo        Starting TemuChatGPT
echo ========================================
echo.

REM Find Ollama
set "OLLAMA_EXE=%LOCALAPPDATA%\Programs\Ollama\ollama.exe"
if not exist "%OLLAMA_EXE%" (
    for /f "delims=" %%I in ('where ollama 2^>nul') do set "OLLAMA_EXE=%%I"
)

if not exist "%OLLAMA_EXE%" (
    where ollama >nul 2>&1
    if errorlevel 1 (
        echo Ollama could not be found. Please check that Ollama is installed.
        pause
        exit /b 1
    )
    set "OLLAMA_EXE=ollama"
)

REM Start Ollama only if its local API is not already responding
curl.exe -s -f http://127.0.0.1:11434/api/tags >nul 2>&1
if errorlevel 1 (
    echo Starting Ollama...
    start "" /min "%OLLAMA_EXE%" serve
    timeout /t 5 /nobreak >nul
) else (
    echo Ollama is already running.
)

REM Check Python
where python >nul 2>&1
if errorlevel 1 (
    echo Python could not be found. Please install Python and try again.
    pause
    exit /b 1
)

if not exist "server.py" (
    echo server.py was not found. Put this launcher inside the TemuChatGPT folder.
    pause
    exit /b 1
)

echo Starting the TemuChatGPT server...
start "TemuChatGPT Server" cmd /k "cd /d ""%~dp0"" && python server.py"

timeout /t 3 /nobreak >nul
start "" "http://localhost:8000"

echo.
echo TemuChatGPT should now be opening in your browser.
echo Keep the server window open while you use it.
echo You can close that window when you are finished.
echo.
timeout /t 5
endlocal
