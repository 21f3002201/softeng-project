param(
    [string]$BindHost = "127.0.0.1",
    [int]$BackendPort = 8001,
    [int]$FrontendPort = 5173,
    [bool]$KillPortOwner = $true,
    [switch]$OpenBrowser = $true
)

$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$backendDir = Join-Path $repoRoot "backend"
$frontendDir = Join-Path $repoRoot "frontend"
$pythonExe = Join-Path $repoRoot ".venv\Scripts\python.exe"
$npmCmd = Get-Command npm -ErrorAction SilentlyContinue

if (-not (Test-Path $pythonExe)) {
    throw "Python executable not found at $pythonExe"
}

if (-not (Test-Path $backendDir)) {
    throw "Backend folder not found at $backendDir"
}

if (-not (Test-Path $frontendDir)) {
    throw "Frontend folder not found at $frontendDir"
}

if (-not $npmCmd) {
    throw "npm was not found on PATH"
}

function Stop-PortOwner {
    param([int]$Port)
    $listeners = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    if ($listeners) {
        $listeners | Select-Object -ExpandProperty OwningProcess -Unique | ForEach-Object {
            Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue
        }
    }
}

if ($KillPortOwner) {
    Stop-PortOwner -Port $BackendPort
    Stop-PortOwner -Port $FrontendPort
}

$envFile = Join-Path $backendDir ".env"
if (Test-Path $envFile) {
    Get-Content $envFile | ForEach-Object {
        if ($_ -match '^\s*#' -or $_ -notmatch '=') { return }
        $parts = $_ -split '=', 2
        $name = $parts[0].Trim()
        $value = $parts[1].Trim()
        if ($name) {
            Set-Item -Path "Env:$name" -Value $value
        }
    }
}

Write-Host "Starting backend on http://${BindHost}:$BackendPort" -ForegroundColor Cyan
Start-Process -FilePath $pythonExe -ArgumentList @(
    "-m", "uvicorn", "main:app", "--host", $BindHost, "--port", $BackendPort.ToString()
) -WorkingDirectory $backendDir | Out-Null

Write-Host "Starting frontend on http://localhost:$FrontendPort" -ForegroundColor Cyan
$frontendCommand = "Set-Location '$frontendDir'; & '$($npmCmd.Source)' run dev"
Start-Process -FilePath "powershell" -ArgumentList @(
    "-NoProfile",
    "-ExecutionPolicy", "Bypass",
    "-Command", $frontendCommand
) -WorkingDirectory $repoRoot | Out-Null

Write-Host "Waiting for services to become ready..." -ForegroundColor Yellow
for ($i = 0; $i -lt 30; $i++) {
    $backendReady = $false
    $frontendReady = $false
    try {
        Invoke-RestMethod -Uri "http://${BindHost}:$BackendPort/health" -TimeoutSec 2 | Out-Null
        $backendReady = $true
    } catch { }
    try {
        Invoke-WebRequest -Uri "http://localhost:$FrontendPort" -TimeoutSec 2 -UseBasicParsing | Out-Null
        $frontendReady = $true
    } catch { }

    if ($backendReady -and $frontendReady) {
        break
    }

    Start-Sleep -Seconds 1
}

if (-not ($backendReady -and $frontendReady)) {
    throw "Startup check failed. BackendReady=$backendReady FrontendReady=$frontendReady"
}

$frontendUrl = "http://localhost:$FrontendPort"
$backendUrl = "http://${BindHost}:$BackendPort"
$docsUrl = "http://${BindHost}:$BackendPort/docs"

Write-Host "" 
Write-Host "App is running:" -ForegroundColor Green
Write-Host "Frontend: $frontendUrl" -ForegroundColor Green
Write-Host "Backend:  $backendUrl" -ForegroundColor Green
Write-Host "Docs:     $docsUrl" -ForegroundColor Green

if ($OpenBrowser) {
    Start-Process $frontendUrl
}
