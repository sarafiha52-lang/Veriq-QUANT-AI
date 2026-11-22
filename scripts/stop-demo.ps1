# PROJECT Q-VERITAS: SAFE DEMONSTRATION TEARDOWN SCRIPT
# Terminates local FastAPI backend and Cloudflare tunnel processes.

$ErrorActionPreference = "Continue"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent $ScriptDir
$TmpDir = Join-Path $ProjectRoot "tmp"

Write-Host "==========================================================" -ForegroundColor Yellow
Write-Host " PROJECT Q-VERITAS: STOPPING DEMONSTRATION SERVICES" -ForegroundColor Yellow
Write-Host "==========================================================" -ForegroundColor Yellow

# 1. Stop Cloudflare Tunnel
$TunnelPidFile = Join-Path $TmpDir "tunnel.pid"
if (Test-Path $TunnelPidFile) {
    $TunnelPid = Get-Content $TunnelPidFile -ErrorAction SilentlyContinue
    if ($TunnelPid) {
        Write-Host "Terminating Tunnel Process (PID: $TunnelPid)..."
        Stop-Process -Id $TunnelPid -Force -ErrorAction SilentlyContinue
    }
    Remove-Item $TunnelPidFile -Force -ErrorAction SilentlyContinue
}
Get-Process -Name "cloudflared" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Write-Host "Cloudflare tunnel stopped." -ForegroundColor Green

# 2. Stop FastAPI Backend
$BackendPidFile = Join-Path $TmpDir "backend.pid"
if (Test-Path $BackendPidFile) {
    $BackendPid = Get-Content $BackendPidFile -ErrorAction SilentlyContinue
    if ($BackendPid) {
        Write-Host "Terminating FastAPI Backend (PID: $BackendPid)..."
        Stop-Process -Id $BackendPid -Force -ErrorAction SilentlyContinue
    }
    Remove-Item $BackendPidFile -Force -ErrorAction SilentlyContinue
}
Write-Host "FastAPI server stopped." -ForegroundColor Green

Write-Host "Teardown complete. All public endpoints and ports closed." -ForegroundColor Cyan
