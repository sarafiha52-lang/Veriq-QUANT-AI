# PROJECT Q-VERITAS: LOCAL BACKEND STARTUP SCRIPT
# Starts Uvicorn ASGI server hosting FastAPI on 0.0.0.0:8000

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent $ScriptDir
Set-Location $ProjectRoot

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host " PROJECT Q-VERITAS: STARTING FASTAPI BACKEND SERVER" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

# Create tmp directory for PID file
$TmpDir = Join-Path $ProjectRoot "tmp"
if (-not (Test-Path $TmpDir)) {
    New-Item -ItemType Directory -Path $TmpDir | Out-Null
}

$PidFile = Join-Path $TmpDir "backend.pid"

# Check if already running
if (Test-Path $PidFile) {
    $OldPid = Get-Content $PidFile -ErrorAction SilentlyContinue
    if ($OldPid -and (Get-Process -Id $OldPid -ErrorAction SilentlyContinue)) {
        Write-Warning "Backend is already running with PID $OldPid."
        Write-Host "Health check: http://127.0.0.1:8000/api/v1/health"
        exit 0
    }
}

# Determine Python command
$PythonCmd = "python"
if (Test-Path "$ProjectRoot\.venv\Scripts\python.exe") {
    $PythonCmd = "$ProjectRoot\.venv\Scripts\python.exe"
}

Write-Host "Using Python: $PythonCmd"
Write-Host "Binding to 0.0.0.0:8000..."

$Process = Start-Process -FilePath $PythonCmd -ArgumentList "-m uvicorn backend.main:app --app-dir `"$ProjectRoot`" --host 0.0.0.0 --port 8000 --log-level info" -PassThru -NoNewWindow
$Process.Id | Out-File -FilePath $PidFile -Encoding ascii

Write-Host "FastAPI server started with PID $($Process.Id)" -ForegroundColor Green
Write-Host "Waiting for service initialization..."
Start-Sleep -Seconds 3

# Verify health endpoint
try {
    $Response = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/health" -Method Get -TimeoutSec 5
    Write-Host "Health check PASSED: Status = $($Response.status), Device = $($Response.hardware.device)" -ForegroundColor Green
    Write-Host "Interactive Swagger UI: http://127.0.0.1:8000/docs" -ForegroundColor Yellow
} catch {
    Write-Warning "Health check pending or failed. Check console logs."
}
