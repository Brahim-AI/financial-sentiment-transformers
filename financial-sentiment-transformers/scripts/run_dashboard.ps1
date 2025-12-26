# Run Financial Sentiment Dashboard
# This script sets up the Python path and launches the Streamlit dashboard

# Add custom package directory to Python path
$env:PYTHONPATH = "$env:USERPROFILE\.local\python-packages;$env:PYTHONPATH"

Write-Host "===============================================" -ForegroundColor Cyan
Write-Host " Financial Sentiment Analysis Dashboard" -ForegroundColor Cyan
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Starting Streamlit dashboard..." -ForegroundColor Green
Write-Host "The dashboard will open in your browser at http://localhost:8501" -ForegroundColor Yellow
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Gray
Write-Host ""

# Navigate to project directory
Set-Location $PSScriptRoot

# Run Streamlit
python -m streamlit run src/dashboard/app.py
