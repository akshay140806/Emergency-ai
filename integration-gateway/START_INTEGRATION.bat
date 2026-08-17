@echo off
echo ======================================================================
echo     UNIFIED INTEGRATION GATEWAY - STARTUP
echo ======================================================================
echo.

echo Starting ML Backend API (Port 5001)...
start "ML Backend" cmd /k python ml_backend_api.py

timeout /t 3 /nobreak >nul

echo Starting Integration Gateway (Port 5000)...
start "Integration Gateway" cmd /k python gateway.py

echo.
echo ======================================================================
echo SYSTEM STARTED
echo ======================================================================
echo.
echo Components:
echo   - ML Backend API: http://localhost:5001
echo   - Integration Gateway: http://localhost:5000
echo.
echo Connect your components:
echo   - User Dashboard (alerto web): http://localhost:5000/api/user/*
echo   - Admin Dashboard (prism): http://localhost:5000/api/admin/*
echo   - Mobile App (presmatic 2K26): http://localhost:5000/api/mobile/*
echo.
echo WebSocket Namespaces:
echo   - /user - User dashboard real-time updates
echo   - /admin - Admin dashboard real-time updates
echo   - /mobile - Mobile app real-time alerts
echo.
echo Press any key to view logs...
pause
