param(
    [string]$BindHost = "127.0.0.1",
    [int]$BackendPort = 8001,
    [int]$FrontendPort = 5173,
    [string]$Phone = "7352075812",
    [switch]$SendSms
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

Stop-PortOwner -Port $BackendPort
Stop-PortOwner -Port $FrontendPort

Write-Host "Starting backend on http://${BindHost}:$BackendPort" -ForegroundColor Cyan
$backendArgs = @(
    "-NoProfile",
    "-ExecutionPolicy", "Bypass",
    "-File", (Join-Path $repoRoot "scripts\start-backend.ps1"),
    "-BindHost", $BindHost,
    "-Port", $BackendPort.ToString(),
    "-KillPortOwner", "`$true"
)
Start-Process -FilePath "powershell" -ArgumentList $backendArgs -WorkingDirectory $repoRoot | Out-Null

Write-Host "Starting frontend on http://${BindHost}:$FrontendPort" -ForegroundColor Cyan
$frontendArgs = @(
    "run", "dev", "--", "--host", $BindHost, "--port", $FrontendPort.ToString()
)
Start-Process -FilePath $npmCmd.Source -ArgumentList $frontendArgs -WorkingDirectory $frontendDir | Out-Null

Write-Host "Waiting for services to become ready..." -ForegroundColor Yellow
for ($i = 0; $i -lt 30; $i++) {
    $backendReady = $false
    $frontendReady = $false
    try {
        Invoke-RestMethod -Uri "http://${BindHost}:$BackendPort/health" -TimeoutSec 2 | Out-Null
        $backendReady = $true
    } catch { }
    try {
        Invoke-WebRequest -Uri "http://${BindHost}:$FrontendPort" -TimeoutSec 2 | Out-Null
        $frontendReady = $true
    } catch { }

    if ($backendReady -and $frontendReady) {
        break
    }

    Start-Sleep -Seconds 1
}

Write-Host "Opening browser..." -ForegroundColor Cyan
Start-Process "http://${BindHost}:$FrontendPort"

Write-Host "Running marketing preview..." -ForegroundColor Cyan
$testArgs = @(
    "-File", (Join-Path $repoRoot "scripts\test-marketing-campaign.ps1"),
    "-BackendUrl", "http://${BindHost}:$BackendPort",
    "-Phone", $Phone
)
if ($SendSms) {
    $testArgs += "-SendSms"
}
Start-Process -FilePath "powershell" -ArgumentList @("-NoProfile", "-ExecutionPolicy", "Bypass") + $testArgs -WorkingDirectory $repoRoot -Wait

Write-Host "Demo environment is running." -ForegroundColor Green