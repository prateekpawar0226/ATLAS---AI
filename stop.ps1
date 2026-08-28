# ATLAS Graceful Service Shutdown Script
Write-Host "========================================" -ForegroundColor Cyan
Write-Host " Stopping ATLAS AI Employee OS Services " -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

$ports = @(8000, 5173, 5174, 3000)
foreach ($port in $ports) {
    try {
        $connections = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
        foreach ($conn in $connections) {
            $pidToKill = $conn.OwningProcess
            if ($pidToKill -gt 0) {
                Write-Host "Stopping process PID $pidToKill on port $port..." -ForegroundColor Yellow
                Stop-Process -Id $pidToKill -Force -ErrorAction SilentlyContinue
            }
        }
    } catch {
        # ignore errors
    }
}

# Close windows
taskkill /fi "WINDOWTITLE eq ATLAS Backend*" /f /t 2>$null
taskkill /fi "WINDOWTITLE eq ATLAS Frontend*" /f /t 2>$null

Write-Host "`n[OK] All ATLAS services stopped successfully!" -ForegroundColor Green
