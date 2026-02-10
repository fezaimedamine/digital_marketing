# Test script for WhatsApp webhook on PowerShell
# Usage: .\test_webhook.ps1

Write-Host "=" -NoNewline
Write-Host "=" * 50
Write-Host "🧪 Testing WhatsApp AI Agent" -ForegroundColor Cyan
Write-Host "=" -NoNewline
Write-Host "=" * 50
Write-Host ""

# Test 1: Health Check
Write-Host "1️⃣  Testing Health Check..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get
    Write-Host "   ✅ API is healthy: $($health.status)" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Health check failed: $_" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Test 2: Send a test message
Write-Host "2️⃣  Sending test message..." -ForegroundColor Yellow

$body = @{
    from = "21698765432"
    message = "Bonjour, je cherche un laptop"
    phone_entreprise = "21612345678"
} | ConvertTo-Json

Write-Host "   📤 Message: 'Bonjour, je cherche un laptop'" -ForegroundColor Cyan

try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/webhook" `
        -Method Post `
        -ContentType "application/json" `
        -Body $body
    
    Write-Host "   ✅ Message sent successfully!" -ForegroundColor Green
    Write-Host "   📊 Response: $($response | ConvertTo-Json)" -ForegroundColor White
} catch {
    Write-Host "   ❌ Failed to send message: $_" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Test 3: Another message - product search
Write-Host "3️⃣  Testing product search..." -ForegroundColor Yellow

$body2 = @{
    from = "21698765432"
    message = "Quel est le prix du MacBook Pro?"
    phone_entreprise = "21612345678"
} | ConvertTo-Json

Write-Host "   📤 Message: 'Quel est le prix du MacBook Pro?'" -ForegroundColor Cyan

try {
    $response2 = Invoke-RestMethod -Uri "http://localhost:8000/webhook" `
        -Method Post `
        -ContentType "application/json" `
        -Body $body2
    
    Write-Host "   ✅ Message sent successfully!" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Failed to send message: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "=" -NoNewline
Write-Host "=" * 50
Write-Host "✅ All tests completed!" -ForegroundColor Green
Write-Host "Check the worker terminal to see the AI responses" -ForegroundColor Cyan
Write-Host "=" -NoNewline
Write-Host "=" * 50
