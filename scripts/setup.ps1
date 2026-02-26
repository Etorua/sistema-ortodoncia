# Script de instalación y configuración inicial del Sistema de Ortodoncia
# Para Windows PowerShell

Write-Host "=== Sistema de Ortodoncia - Instalación ===" -ForegroundColor Green

# Verificar si Python está instalado
Write-Host "Verificando Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python no está instalado. Por favor instala Python 3.11 o superior." -ForegroundColor Red
    exit 1
}

# Verificar si Node.js está instalado
Write-Host "Verificando Node.js..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version 2>&1
    Write-Host "✓ Node.js $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Node.js no está instalado. Por favor instala Node.js 18 o superior." -ForegroundColor Red
    exit 1
}

# Crear directorio de logs si no existe
if (!(Test-Path "backend\logs")) {
    New-Item -ItemType Directory -Path "backend\logs" -Force
    Write-Host "✓ Directorio de logs creado" -ForegroundColor Green
}

# Configurar backend
Write-Host "`n=== Configurando Backend (Django) ===" -ForegroundColor Cyan
Set-Location backend

# Crear entorno virtual
Write-Host "Creando entorno virtual..." -ForegroundColor Yellow
python -m venv venv

# Activar entorno virtual
Write-Host "Activando entorno virtual..." -ForegroundColor Yellow
& "venv\Scripts\Activate.ps1"

# Instalar dependencias
Write-Host "Instalando dependencias de Python..." -ForegroundColor Yellow
pip install --upgrade pip
pip install -r requirements.txt

# Copiar archivo de configuración
if (!(Test-Path ".env")) {
    Copy-Item "../.env.example" ".env"
    Write-Host "✓ Archivo .env creado desde .env.example" -ForegroundColor Green
    Write-Host "⚠️  Por favor, edita el archivo .env con tu configuración" -ForegroundColor Yellow
}

# Ejecutar migraciones
Write-Host "Ejecutando migraciones de base de datos..." -ForegroundColor Yellow
python manage.py migrate

# Crear superusuario (opcional)
Write-Host "`n¿Deseas crear un superusuario? (y/N): " -ForegroundColor Yellow -NoNewline
$createSuperuser = Read-Host
if ($createSuperuser -eq "y" -or $createSuperuser -eq "Y") {
    python manage.py createsuperuser
}

# Recopilar archivos estáticos
Write-Host "Recopilando archivos estáticos..." -ForegroundColor Yellow
python manage.py collectstatic --noinput

Write-Host "✓ Backend configurado exitosamente" -ForegroundColor Green

# Volver al directorio raíz
Set-Location ..

# Configurar frontend
Write-Host "`n=== Configurando Frontend (React) ===" -ForegroundColor Cyan
Set-Location frontend

# Instalar dependencias
Write-Host "Instalando dependencias de Node.js..." -ForegroundColor Yellow
npm install

Write-Host "✓ Frontend configurado exitosamente" -ForegroundColor Green

# Volver al directorio raíz
Set-Location ..

Write-Host "`n=== ¡Instalación completada! ===" -ForegroundColor Green
Write-Host "Para iniciar el sistema:" -ForegroundColor White
Write-Host "1. Backend:  cd backend && venv\Scripts\Activate.ps1 && python manage.py runserver" -ForegroundColor Cyan
Write-Host "2. Frontend: cd frontend && npm start" -ForegroundColor Cyan
Write-Host "`nO usa Docker: docker-compose up -d" -ForegroundColor Cyan
Write-Host "`nAccede a:" -ForegroundColor White
Write-Host "- Frontend: http://localhost:3000" -ForegroundColor Green
Write-Host "- API: http://localhost:8000/api/v1/" -ForegroundColor Green
Write-Host "- Admin: http://localhost:8000/admin/" -ForegroundColor Green
Write-Host "- Docs: http://localhost:8000/api/docs/" -ForegroundColor Green