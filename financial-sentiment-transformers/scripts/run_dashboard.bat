@echo off
REM Run Financial Sentiment Dashboard

REM Add custom package directory to Python path
set PYTHONPATH=%USERPROFILE%\.local\python-packages;%PYTHONPATH%

echo ===============================================
echo  Financial Sentiment Analysis Dashboard
echo ===============================================
echo.
echo Starting Streamlit dashboard...
echo The dashboard will open in your browser at http://localhost:8501
echo.
echo Press Ctrl+C to stop the server
echo.

REM Navigate to script directory
cd /d %~dp0

REM Run Streamlit
python -m streamlit run src\dashboard\app.py

pause
