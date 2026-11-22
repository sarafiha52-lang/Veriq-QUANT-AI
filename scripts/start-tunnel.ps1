# PROJECT Q-VERITAS: CLOUDFLARE QUICK TUNNEL INITIALIZATION SCRIPT
# Exposes local port 8000 via a temporary, free public HTTPS tunnel

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent $ScriptDir
Set-Location $ProjectRoot

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host " PROJECT Q-VERITAS: CLOUDFLARE QUICK TUNNEL LAUNCHER" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

$TmpDir = Join-Path $ProjectRoot "tmp"
if (-not (Test-Path $TmpDir)) {
    New-Item -ItemType Directory -Path $TmpDir | Out-Null
}

$PidFile = Join-Path $TmpDir "tunnel.pid"
$LogFile = Join-Path $TmpDir "cloudflared.log"

# Check if cloudflared is installed
$Cloudflared = Get-Command cloudflared -ErrorAction SilentlyContinue
if (-not $Cloudflared) {
    Write-Host "cloudflared not detected in PATH. Downloading standalone binary..." -ForegroundColor Yellow
    $BinUrl = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe"
    $TargetExe = Join-Path $TmpDir "cloudflared.exe"
    if (-not (Test-Path $TargetExe)) {
        curl.exe -L -o $TargetExe $BinUrl
    }
    $CloudflaredPath = $TargetExe
} else {
    $CloudflaredPath = $Cloudflared.Source
}

Write-Host "Using Cloudflared binary: $CloudflaredPath"
Write-Host "Launching ephemeral tunnel to http://127.0.0.1:8000..."

# Start tunnel process redirected to logfile
$Process = Start-Process -FilePath $CloudflaredPath -ArgumentList "tunnel --url http://127.0.0.1:8000 --no-autoupdate" -PassThru -NoNewWindow -RedirectStandardError $LogFile
$Process.Id | Out-File -FilePath $PidFile -Encoding ascii

Write-Host "Tunnel daemon launched with PID $($Process.Id)."
Write-Host "Detecting assigned public HTTPS URL..."

# Poll logfile for assigned URL
$TunnelUrl = $null
for ($i = 0; $i -lt 15; $i++) {
    Start-Sleep -Seconds 1
    if (Test-Path $LogFile) {
        $Content = Get-Content $LogFile -Raw
        if ($Content -match 'https://[a-zA-Z0-9-]+\.trycloudflare\.com') {
            $TunnelUrl = $Matches[0]
            break
        }
    }
}

if ($TunnelUrl) {
    Write-Host "==========================================================" -ForegroundColor Green
    Write-Host " PUBLIC LIVE DEMO ENDPOINT ASSIGNED:" -ForegroundColor Green
    Write-Host " $TunnelUrl" -ForegroundColor Cyan
    Write-Host "==========================================================" -ForegroundColor Green
    Write-Host "Configure this URL as INTERNAL_BACKEND_URL in Netlify or frontend/.env"
    Write-Host "Swagger Docs: $TunnelUrl/docs"
} else {
    Write-Warning "Tunnel URL extraction timed out. Check log: $LogFile"
}
