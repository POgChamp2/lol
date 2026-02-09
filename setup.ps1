# AI Agent Setup Script for Windows
# Run this in PowerShell: .\setup.ps1

$ErrorActionPreference = "Stop"

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "  AI Agent Setup - 30 Minute Guide  " -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Check if running as admin for winget
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

# Step 1: Check Python
Write-Host "[1/5] Checking Python..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "  ✓ $pythonVersion found" -ForegroundColor Green
} else {
    Write-Host "  ✗ Python not found!" -ForegroundColor Red
    Write-Host "  Install Python 3.10+ from https://python.org" -ForegroundColor Yellow
    exit 1
}

# Step 2: Check Ollama
Write-Host ""
Write-Host "[2/5] Checking Ollama..." -ForegroundColor Yellow
$ollamaCheck = ollama --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "  ✓ Ollama found" -ForegroundColor Green
} else {
    Write-Host "  ✗ Ollama not found" -ForegroundColor Red
    Write-Host ""
    Write-Host "  Installing Ollama..." -ForegroundColor Yellow
    
    if ($isAdmin) {
        try {
            winget install Ollama.Ollama -e --accept-source-agreements --accept-package-agreements
            Write-Host "  ✓ Ollama installed" -ForegroundColor Green
        } catch {
            Write-Host "  Please install Ollama manually from: https://ollama.ai" -ForegroundColor Yellow
        }
    } else {
        Write-Host "  Please install Ollama from: https://ollama.ai" -ForegroundColor Yellow
        Write-Host "  Or run this script as Administrator to auto-install" -ForegroundColor Yellow
    }
}

# Step 3: Create virtual environment
Write-Host ""
Write-Host "[3/5] Setting up Python environment..." -ForegroundColor Yellow
if (Test-Path "venv") {
    Write-Host "  Virtual environment already exists" -ForegroundColor Green
} else {
    python -m venv venv
    Write-Host "  ✓ Created virtual environment" -ForegroundColor Green
}

# Activate venv
.\venv\Scripts\Activate.ps1
Write-Host "  ✓ Activated virtual environment" -ForegroundColor Green

# Step 4: Install dependencies
Write-Host ""
Write-Host "[4/5] Installing Python dependencies..." -ForegroundColor Yellow
pip install --upgrade pip -q
pip install -r requirements.txt -q
Write-Host "  ✓ Dependencies installed" -ForegroundColor Green

# Step 5: Check Ollama server and model
Write-Host ""
Write-Host "[5/5] Checking Ollama setup..." -ForegroundColor Yellow

# Try to connect to Ollama
$ollamaRunning = $false
try {
    $response = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -Method GET -TimeoutSec 2
    $ollamaRunning = $true
} catch {
    $ollamaRunning = $false
}

if ($ollamaRunning) {
    Write-Host "  ✓ Ollama server is running" -ForegroundColor Green
    
    # Check for models
    $models = ollama list 2>&1
    if ($models -match "llama") {
        Write-Host "  ✓ Model available" -ForegroundColor Green
    } else {
        Write-Host "  Pulling default model (llama3.2:3b)..." -ForegroundColor Yellow
        Write-Host "  This may take a few minutes..." -ForegroundColor Yellow
        ollama pull llama3.2:3b
    }
} else {
    Write-Host "  ✗ Ollama server not running" -ForegroundColor Red
    Write-Host ""
    Write-Host "  To start Ollama, open a new terminal and run:" -ForegroundColor Yellow
    Write-Host "    ollama serve" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "  Then pull a model:" -ForegroundColor Yellow
    Write-Host "    ollama pull llama3.2:3b" -ForegroundColor Cyan
}

# Done
Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "           Setup Complete!           " -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Quick Start:" -ForegroundColor Yellow
Write-Host ""
Write-Host "  1. Start Ollama (if not running):" -ForegroundColor White
Write-Host "     ollama serve" -ForegroundColor Cyan
Write-Host ""
Write-Host "  2. Run the interactive agent:" -ForegroundColor White
Write-Host "     python agent.py" -ForegroundColor Cyan
Write-Host ""
Write-Host "  3. Or start the API server:" -ForegroundColor White
Write-Host "     python api_server.py" -ForegroundColor Cyan
Write-Host "     Then open: http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
Write-Host "  4. Test with example:" -ForegroundColor White
Write-Host "     python examples\chat_example.py" -ForegroundColor Cyan
Write-Host ""
