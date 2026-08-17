@echo off
REM ============================================================================
REM UNIFIED INTEGRATION SYSTEM - STARTUP SCRIPT
REM Starts all components of the emergency response system
REM ============================================================================

echo.
echo ========================================================================
echo    UNIFIED EMERGENCY RESPONSE INTEGRATION SYSTEM
echo ========================================================================
echo.
echo Starting all components...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)

REM Create logs directory
if not exist "logs" mkdir logs

echo [1/5] Starting ML Backend API (Port 5001)...
start "ML Backend API" cmd /k "python ml_backend_api.py > logs\ml_backend.log 2>&1"
timeout /t 3 /nobreak >nul

echo [2/5] Starting Integration Gateway (Port 5000)...
start "Integration Gateway" cmd /k "python gateway.py > logs\gateway.log 2>&1"
timeout /t 3 /nobreak >nul

echo [3/5] Starting Alerto Web Adapter (Port 8000)...
cd ..\emergency-ai\alertoweb
start "Alerto Web Adapter" cmd /k "python gateway_adapter.py > ..\..\integration-gateway\logs\alerto_adapter.log 2>&1"
cd ..\..\integration-gateway
timeout /t 2 /nobreak >nul

echo [4/5] Starting Presmatic 2K26 Proxy (Port 8001)...
cd "..\emergency-ai\perismatic 2k26"
start "Presmatic 2K26 Proxy" cmd /k "python gateway_proxy.py > ..\..\integration-gateway\logs\mobile_proxy.log 2>&1"
cd ..\..\integration-gateway
timeout /t 2 /nobreak >nul

echo [5/5] All components started!
echo.
echo ========================================================================
echo    SYSTEM STATUS
echo ========================================================================
echo.
echo  ML Backend API:        http://localhost:5001
echo  Integration Gateway:   http://localhost:5000
echo  Alerto Web Adapter:    http://localhost:8000
echo  Mobile App Proxy:      http://localhost:8001
echo.
echo ========================================================================
echo    NEXT STEPS
echo ========================================================================
echo.
echo  1. Start Alerto Web (User Dashboard):
echo     cd ..\emergency-ai\alertoweb
echo     streamlit run app.py
echo.
echo  2. Open Prism Dashboard (Admin):
echo     Open: ..\emergency-ai\Prism\dashboard.html
echo     (Make sure gateway-integration.js is included)
echo.
echo  3. Start Mobile App (Presmatic 2K26):
echo     cd "..\emergency-ai\perismatic 2k26\backend"
echo     python main.py
echo.
echo ========================================================================
echo.
echo  Logs are saved in: integration-gateway\logs\
echo.
echo  Press Ctrl+C in each window to stop components
echo.
pause
