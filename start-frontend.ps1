Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  MediSense-AI — Starting Frontend Server " -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "App will be available at: http://localhost:5173" -ForegroundColor Green
Write-Host ""
Write-Host "Press Ctrl+C to stop the server." -ForegroundColor Yellow
Write-Host ""

Set-Location "$PSScriptRoot\frontend"
npm run dev
