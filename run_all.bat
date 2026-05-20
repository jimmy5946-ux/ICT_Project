@echo off
echo ============================================
echo   Heart Rate Monitor - Starting All Services
echo ============================================

echo [1/2] Starting FastAPI Server...
start "FastAPI Server" cmd /k "cd /d %~dp0 && venv\Scripts\activate && uvicorn src.server:app --port 8000"

timeout /t 3 /nobreak > nul

echo [2/2] Starting BPM Generator...
start "BPM Generator" cmd /k "cd /d %~dp0 && venv\Scripts\activate && python src/generator.py"

echo.
echo All services started!
echo.
echo  Open dashboard/dashboard.html in your browser to view the live dashboard.
echo  API: http://localhost:8000
echo.
pause
