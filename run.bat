@echo off
echo ========================================================
echo      AI Resume Screening ^& Job Matching Platform
echo ========================================================
echo.
echo Starting Backend Server...
start cmd /k "call venv\Scripts\activate && set PYTHONPATH=%PYTHONPATH%;. && uvicorn backend.main:app --reload --port 8000"
echo Backend started on http://localhost:8000
echo.
echo Starting Frontend Application...
timeout /t 3 >nul
start cmd /k "call venv\Scripts\activate && streamlit run frontend/app.py"
echo Frontend started on http://localhost:8501
echo.
echo ========================================================
echo      Both services are running!
echo      Access the app at: http://localhost:8501
echo ========================================================
pause
