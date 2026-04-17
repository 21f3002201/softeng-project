#!/usr/bin/env pwsh
<#!
.SYNOPSIS
Tests AI marketing preview and (optionally) Twilio SMS send for the allowed preview phone.
#>

param(
    [string]$BackendUrl = "http://127.0.0.1:8000",
    [string]$Phone = "7352075812",
    [switch]$SendSms
)

$ErrorActionPreference = "Stop"

Write-Host "=== Marketing Campaign Test ===" -ForegroundColor Cyan
Write-Host "Backend URL: $BackendUrl" -ForegroundColor Gray
Write-Host "Phone: $Phone" -ForegroundColor Gray
Write-Host ""

# 1) Preview message generation
Write-Host "1) Testing preview endpoint..." -ForegroundColor Yellow
$preview = Invoke-RestMethod `
    -Uri "$BackendUrl/ai/marketing/preview" `
    -Method Post `
    -ContentType "application/json" `
    -Body (@{ phone = $Phone } | ConvertTo-Json)

Write-Host "Preview OK" -ForegroundColor Green
Write-Host "Order Count: $($preview.order_count)" -ForegroundColor Gray
Write-Host "Top Dishes: $($preview.top_dishes -join ', ')" -ForegroundColor Gray
Write-Host "Generated Message:" -ForegroundColor Gray
Write-Host "$($preview.generated_message)" -ForegroundColor White
Write-Host ""

if (-not $SendSms) {
    Write-Host "2) SMS send skipped. Use -SendSms to actually send via Twilio." -ForegroundColor Yellow
    exit 0
}

# 2) Send message via Twilio
Write-Host "2) Testing send endpoint..." -ForegroundColor Yellow
$send = Invoke-RestMethod `
    -Uri "$BackendUrl/ai/marketing/send" `
    -Method Post `
    -ContentType "application/json" `
    -Body (@{ phone = $Phone } | ConvertTo-Json)

Write-Host "Send OK" -ForegroundColor Green
Write-Host "Provider: $($send.provider)" -ForegroundColor Gray
Write-Host "Sent: $($send.sent)" -ForegroundColor Gray
Write-Host "Generated Message:" -ForegroundColor Gray
Write-Host "$($send.generated_message)" -ForegroundColor White
