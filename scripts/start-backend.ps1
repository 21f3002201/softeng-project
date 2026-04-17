param(
    [string]$BindHost = "127.0.0.1",
    [int]$Port = 8001,
    [switch]$KillPortOwner = $true,
    [switch]$Reload = $false
)

$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$backendDir = Join-Path $repoRoot "backend"
$pythonExe = Join-Path $repoRoot ".venv\Scripts\python.exe"
$envFile = Join-Path $backendDir ".env"

if (-not (Test-Path $pythonExe)) {
    throw "Python executable not found at $pythonExe"
}

if (-not (Test-Path $backendDir)) {
    throw "Backend folder not found at $backendDir"
}

if ($KillPortOwner) {
    $listener = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    if ($listener) {
        $listener | Select-Object -ExpandProperty OwningProcess -Unique | ForEach-Object {
            Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue
        }
    }
}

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

Set-Location $backendDir
Write-Host "Starting backend on http://${BindHost}:$Port" -ForegroundColor Cyan
if ($Reload) {
    & $pythonExe -m uvicorn main:app --reload --host $BindHost --port $Port
}
else {
    & $pythonExe -m uvicorn main:app --host $BindHost --port $Port
}
