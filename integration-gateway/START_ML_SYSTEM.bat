@echo off
echo ========================================================================
echo   EMERGENCY AI - COMPLETE ML INTEGRATED SYSTEM
echo ========================================================================
echo.
echo Starting all services with ML integration...
echo.

echo [1/5] Starting ML Backend (Port 5001)...
start "ML Backend" cmd /k "cd /d %~dp0 && python ml_backend_api.py"
timeout /t 3 /nobreak >nul

echo [2/5] Starting Integration Gateway (Port 5000)...
start "Integration Gateway" cmd /k "cd /d %~dp0 && python gateway.py"
timeout /t 3 /nobreak >nul

echo [3/5] Starting Mobile Proxy (Port 8001)...
start "Mobile Proxy" cmd /k "cd /d %~dp0\..\emergency-ai\perismatic 2k26 && python gateway_proxy.py"
timeout /t 2 /nobreak >nul

echo [4/5] Starting Web Dashboard Adapter (Port 8000)...
start "Web Adapter" cmd /k "cd /d %~dp0\..\emergency-ai\alertoweb && python gateway_adapter.py"
timeout /t 2 /nobreak >nul

echo [5/5] Starting Mobile App Server (Port 8002)...
start "Mobile App" cmd /k "cd /d %~dp0\..\emergency-ai\perismatic 2k26\backend\static && python -m http.server 8002"
timeout /t 2 /nobreak >nul

echo.
echo ========================================================================
echo   ALL SERVICES STARTED!
echo ========================================================================
echo.
echo Services running:
echo   - ML Backend:        http://localhost:5001
echo   - Gateway:           http://localhost:5000
echo   - Mobile Proxy:      http://localhost:8001
echo   - Web Adapter:       http://localhost:8000
echo   - Mobile App:        http://localhost:8002
echo.
echo Optional services (start manually if needed):
echo   - Demo Simulator:    python integration-gateway/demo_call_simulator.py
echo   - Phone Integration: python integration-gateway/phone_integration.py
echo.
echo ========================================================================
echo   TESTING ML INTEGRATION
echo ========================================================================
echo.
echo Waiting 5 seconds for services to initialize...
timeout /t 5 /nobreak >nul

echo Running ML integration tests...
python test_ml_integration.py

echo.
echo ========================================================================
echo Press any key to stop all services...
pause >nul

taskkill /FI "WindowTitle eq ML Backend*" /T /F >nul 2>&1
taskkill /FI "WindowTitle eq Integration Gateway*" /T /F >nul 2>&1
taskkill /FI "WindowTitle eq Mobile Proxy*" /T /F >nul 2>&1
taskkill /FI "WindowTitle eq Web Adapter*" /T /F >nul 2>&1
taskkill /FI "WindowTitle eq Mobile App*" /T /F >nul 2>&1

echo All services stopped.
