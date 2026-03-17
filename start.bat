@echo off
echo Starting News Messenger Web Application...
echo.

REM Check if database exists
if not exist ".tmp\news_messenger.db" (
    echo Initializing database...
    py tools\db_init.py
    echo.
)

REM Check if .env exists
if not exist ".env" (
    echo WARNING: .env file not found!
    echo Please copy .env.example to .env and configure your API keys.
    echo.
    pause
    exit /b 1
)

REM Start Flask application
echo Starting Flask server on http://localhost:5000
echo Press Ctrl+C to stop the server
echo.
py app.py
