<#
.SYNOPSIS
Kill any process listening on a given TCP port (default: 8000).

.EXAMPLE
.\scripts\kill_port.ps1          # frees port 8000 (FastAPI / uvicorn)
.\scripts\kill_port.ps1 8501     # frees port 8501 (Streamlit)
#>

param(
    [int]$Port = 8000
)

$connections = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue

if (-not $connections) {
    Write-Host "No process is using port $Port."
    exit 0
}

$pids = $connections | Select-Object -ExpandProperty OwningProcess -Unique
foreach ($procId in $pids) {
    Write-Host "Stopping PID $procId on port $Port..."
    Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue
}

Write-Host "Port $Port is now free."
