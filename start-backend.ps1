Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  MediSense-AI — Starting Backend Server  " -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "API will be available at: http://127.0.0.1:8000" -ForegroundColor Green
Write-Host "API Docs (Swagger UI):    http://127.0.0.1:8000/docs" -ForegroundColor Green
Write-Host ""
Write-Host "Press Ctrl+C to stop the server." -ForegroundColor Yellow
Write-Host ""

Set-Location "$PSScriptRoot\backend"
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
