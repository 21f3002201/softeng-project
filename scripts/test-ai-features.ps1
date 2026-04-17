#!/usr/bin/env pwsh
<#
.SYNOPSIS
Test all AI features: semantic search, health check, and marketing campaigns.
#>

param(
    [string]$BackendUrl = "http://127.0.0.1:8000",
    [string]$TestPhone = "7352075812"
)

$ErrorActionPreference = "Continue"

Write-Host "=== AI Feature Test Suite ===" -ForegroundColor Cyan
Write-Host "Backend URL: $BackendUrl`n" -ForegroundColor Gray

# Test 1: Health Check
Write-Host "Test 1: AI Health Check" -ForegroundColor Yellow
try {
    $healthResponse = Invoke-RestMethod -Uri "$BackendUrl/ai/health" -Method Get
    if ($healthResponse.database_ok -and $healthResponse.openai_key_configured) {
        Write-Host "✓ Health Check PASSED" -ForegroundColor Green
        Write-Host "  - Database: $($healthResponse.database_ok)"
        Write-Host "  - OpenAI Configured: $($healthResponse.openai_key_configured)"
        Write-Host "  - OpenAI Check: $($healthResponse.openai_check_ok)`n"
    } else {
        Write-Host "✗ Health Check FAILED" -ForegroundColor Red
        Write-Host "  - Database OK: $($healthResponse.database_ok)"
        Write-Host "  - OpenAI Configured: $($healthResponse.openai_key_configured)"
        Write-Host ""
    }
} catch {
    Write-Host "✗ Health Check ERROR: $_`n" -ForegroundColor Red
}

# Test 2: Marketing Preview
Write-Host "Test 2: Marketing Campaign Preview" -ForegroundColor Yellow
try {
    $payload = @{ phone = $TestPhone } | ConvertTo-Json
    $previewResponse = Invoke-RestMethod -Uri "$BackendUrl/ai/marketing/preview" `
        -Method Post `
        -ContentType "application/json" `
        -Body $payload
    
    Write-Host "✓ Marketing Preview PASSED" -ForegroundColor Green
    Write-Host "  - Phone: $($previewResponse.phone)"
    Write-Host "  - Order Count: $($previewResponse.order_count)"
    Write-Host "  - Top Dishes: $($previewResponse.top_dishes -join ', ')"
    Write-Host "  - Generated Message: '$($previewResponse.generated_message)'`n"
} catch {
    Write-Host "✗ Marketing Preview ERROR: $_`n" -ForegroundColor Red
}

# Test 3: Marketing Send
Write-Host "Test 3: Marketing Campaign Send (Twilio)" -ForegroundColor Yellow
try {
    $sendPayload = @{ phone = $TestPhone } | ConvertTo-Json
    $sendResponse = Invoke-RestMethod -Uri "$BackendUrl/ai/marketing/send" `
        -Method Post `
        -ContentType "application/json" `
        -Body $sendPayload
    
    Write-Host "✓ Marketing Send PASSED" -ForegroundColor Green
    Write-Host "  - Phone: $($sendResponse.phone)"
    Write-Host "  - Sent: $($sendResponse.sent)"
    Write-Host "  - Provider: $($sendResponse.provider)"
    Write-Host "  - Message: '$($sendResponse.generated_message)'`n"
} catch {
    Write-Host "✗ Marketing Send ERROR: $_`n" -ForegroundColor Red
}

# Test 4: Semantic Search Health
Write-Host "Test 4: Semantic Search (Backend)" -ForegroundColor Yellow
try {
    $uri = $BackendUrl + "/ai/semantic/search?query=paneer`&limit=5"
    $searchResponse = Invoke-RestMethod -Uri $uri -Method Get
    
    if ($searchResponse.results.Count -gt 0) {
        Write-Host "✓ Semantic Search PASSED" -ForegroundColor Green
        Write-Host "  - Query: $($searchResponse.query)"
        Write-Host "  - Results: $($searchResponse.results.Count) dishes found"
        foreach ($dish in $searchResponse.results | Select-Object -First 3) {
            Write-Host "    • $($dish.name) - ₹$($dish.price) (Similarity: $(($dish.similarity * 100).ToString("F1"))%)"
        }
        Write-Host ""
    }
    else {
        Write-Host "⚠ Semantic Search returned no results" -ForegroundColor Yellow
        Write-Host "  - Ensure menu embeddings are indexed: POST /ai/semantic/reindex-menu`n"
    }
}
catch {
    Write-Host "⚠ Semantic Search error (may use fallback text search)" -ForegroundColor Yellow
    Write-Host "  - Expected if OpenAI quota exhausted or no embeddings indexed.`n"
}

Write-Host "=== Test Summary ===" -ForegroundColor Cyan
Write-Host "Frontend: http://localhost:5173" -ForegroundColor Gray
Write-Host "Backend API Docs: $BackendUrl/docs" -ForegroundColor Gray
Write-Host ""
Write-Host "To test the full flow:" -ForegroundColor Yellow
Write-Host "1. Open http://localhost:5173 in your browser"
Write-Host "2. Login with credentials (cashier/manager/etc)"
Write-Host "3. Navigate to Customer > Menu"
Write-Host "4. Search for dishes (e.g., 'paneer', 'biryani')" -ForegroundColor Gray
