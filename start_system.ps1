# Script de inicio para Sistema de Ortodoncia (Solo Backend)
$ErrorActionPreference = "Stop"

Write-Host "=== Iniciando Sistema de Ortodoncia ===" -ForegroundColor Cyan

# 1. Obtener IP Local
try {
    $ip = (Get-NetIPAddress -AddressFamily IPv4 -InterfaceAlias "Wi-Fi","Ethernet" | Where-Object { $_.IPAddress -like "192.168.*" }).IPAddress | Select-Object -First 1
} catch {
    $ip = "127.0.0.1"
}

if (-not $ip) { $ip = "127.0.0.1" }

Write-Host "IP Detectada: $ip" -ForegroundColor Green

# 2. Configurar rutas
$scriptPath = $PSScriptRoot
$backendPath = Join-Path $scriptPath "backend"

# 3. Iniciar Backend
Write-Host "Iniciando Backend Django..." -ForegroundColor Yellow
Set-Location $backendPath

# Activar entorno virtual
if (Test-Path "venv") {
    .\venv\Scripts\Activate.ps1
} else {
    Write-Host "Creando entorno virtual..."
    python -m venv venv
    .\venv\Scripts\Activate.ps1
    pip install -r requirements.txt
}

# Migraciones básicas
python manage.py migrate --noinput

Write-Host "---------------------------------------------------" -ForegroundColor Green
Write-Host "EL SISTEMA ESTA LISTO" -ForegroundColor Green
Write-Host "Accede desde esta PC: http://localhost:8000" -ForegroundColor Cyan
Write-Host "Accede desde otros PC: http://$($ip):8000" -ForegroundColor Cyan
Write-Host "---------------------------------------------------" -ForegroundColor Green

# Ejecutar servidor
python manage.py runserver 0.0.0.0:8000
