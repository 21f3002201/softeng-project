param(
    [string]$ApiBase = "http://127.0.0.1:8000",
    [string]$RestaurantId = "",
    [switch]$DeepOpenAICheck
)

$ErrorActionPreference = "Stop"

Write-Host "Checking AI readiness..." -ForegroundColor Cyan
$healthUrl = "$ApiBase/ai/health"
if ($DeepOpenAICheck) {
    $healthUrl += "?deep_openai_check=true"
}
$health = Invoke-RestMethod -Method Get -Uri $healthUrl
$health | ConvertTo-Json -Depth 6

if (-not $health.database_ok) {
    throw "Database is not ready. Check DATABASE_URL and DB connectivity."
}
if (-not $health.openai_key_configured) {
    throw "OPENAI_API_KEY is not configured. Add it to backend/.env or env vars."
}
if (-not $health.openai_check_ok) {
    throw "OpenAI check failed. Use -DeepOpenAICheck for details and verify key/network."
}

Write-Host "Reindexing menu embeddings..." -ForegroundColor Cyan
$uri = "$ApiBase/ai/semantic/reindex-menu"
if ($RestaurantId -ne "") {
    $uri += "?restaurant_id=$RestaurantId"
}

$result = Invoke-RestMethod -Method Post -Uri $uri
Write-Host "Reindex complete:" -ForegroundColor Green
$result | ConvertTo-Json -Depth 5
