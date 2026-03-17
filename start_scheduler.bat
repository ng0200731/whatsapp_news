@echo off
echo Starting News Messenger Automation Scheduler...
echo.
echo This will check for due automation rules every 5 minutes.
echo Press Ctrl+C to stop the scheduler.
echo.

REM Check if .env exists
if not exist ".env" (
    echo WARNING: .env file not found!
    echo Please configure your API keys before running automation.
    pause
    exit /b 1
)

REM Start scheduler
py tools\process_automation_rules.py
