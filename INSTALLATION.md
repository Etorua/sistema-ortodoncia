# Guía de Instalación - Sistema de Ortodoncia 🦷

## Requisitos Previos

Antes de comenzar, asegúrate de tener instalados los siguientes programas:

### Software Requerido
- **Python 3.11 o superior** - [Descargar aquí](https://www.python.org/downloads/)
- **Node.js 18 o superior** - [Descargar aquí](https://nodejs.org/)
- **Git** - [Descargar aquí](https://git-scm.com/)

### Software Opcional (Recomendado)
- **PostgreSQL 14+** - [Descargar aquí](https://www.postgresql.org/download/)
- **Redis 6+** - [Descargar aquí](https://redis.io/download)
- **Docker Desktop** - [Descargar aquí](https://www.docker.com/products/docker-desktop)

## 🚀 Instalación Rápida con Docker

### 1. Clonar el repositorio
```bash
git clone [URL-del-repositorio]
cd sistema-ortodoncia
```

### 2. Configurar variables de entorno
```bash
cp .env.example .env
# Editar el archivo .env con tu configuración
```

### 3. Levantar los servicios
```bash
docker-compose up -d
```

### 4. Ejecutar migraciones iniciales
```bash
docker-compose exec backend python manage.py migrate
docker-compose exec backend python manage.py createsuperuser
```

### 5. Acceder al sistema
- **Frontend**: http://localhost:3000
- **API**: http://localhost:8000/api/v1/
- **Admin**: http://localhost:8000/admin/
- **Documentación**: http://localhost:8000/api/docs/

## 📋 Instalación Manual

### Paso 1: Configuración del Backend (Django)

#### 1.1 Navegar al directorio del backend
```bash
cd backend
```

#### 1.2 Crear entorno virtual
**Windows:**
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

**macOS/Linux:**
```bash
python -m venv venv
source venv/bin/activate
```

#### 1.3 Instalar dependencias
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

#### 1.4 Configurar variables de entorno
```bash
cp ../.env.example .env
# Editar .env con tu configuración
```

#### 1.5 Configurar base de datos
**Con SQLite (desarrollo):**
```bash
python manage.py migrate
```

**Con PostgreSQL (recomendado):**
1. Crear base de datos:
```sql
CREATE DATABASE sistema_ortodoncia;
CREATE USER ortodoncia_user WITH PASSWORD 'tu_password';
GRANT ALL PRIVILEGES ON DATABASE sistema_ortodoncia TO ortodoncia_user;
```

2. Actualizar .env:
```env
DATABASE_URL=postgresql://ortodoncia_user:tu_password@localhost:5432/sistema_ortodoncia
```

3. Ejecutar migraciones:
```bash
python manage.py migrate
```

#### 1.6 Crear superusuario
```bash
python manage.py createsuperuser
```

#### 1.7 Cargar datos iniciales (opcional)
```bash
python manage.py loaddata fixtures/initial_data.json
```

#### 1.8 Iniciar servidor de desarrollo
```bash
python manage.py runserver
```

### Paso 2: Configuración del Frontend (React)

#### 2.1 Navegar al directorio del frontend
```bash
cd ../frontend
```

#### 2.2 Instalar dependencias
```bash
npm install
```

#### 2.3 Configurar variables de entorno
```bash
# Crear archivo .env.local
echo "REACT_APP_API_URL=http://localhost:8000/api/v1" > .env.local
```

#### 2.4 Iniciar servidor de desarrollo
```bash
npm start
```

### Paso 3: Configuración de Servicios Adicionales

#### 3.1 Redis (para cache y tareas asíncronas)
**Windows (con Chocolatey):**
```powershell
choco install redis-64
redis-server
```

**macOS:**
```bash
brew install redis
brew services start redis
```

**Linux (Ubuntu):**
```bash
sudo apt install redis-server
sudo systemctl start redis-server
```

#### 3.2 Celery (tareas en segundo plano)
En una nueva terminal, con el entorno virtual activado:
```bash
cd backend
celery -A config worker -l info
```

En otra terminal para tareas programadas:
```bash
celery -A config beat -l info
```

## ⚙️ Configuración Adicional

### Configuración de Email

#### Gmail (recomendado para desarrollo)
1. Habilitar autenticación de 2 factores
2. Generar contraseña de aplicación
3. Actualizar .env:
```env
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=tu-email@gmail.com
EMAIL_HOST_PASSWORD=tu-app-password
```

### Configuración de SMS (Twilio)
1. Crear cuenta en [Twilio](https://www.twilio.com/)
2. Obtener credenciales
3. Actualizar .env:
```env
TWILIO_ACCOUNT_SID=tu_account_sid
TWILIO_AUTH_TOKEN=tu_auth_token
TWILIO_PHONE_NUMBER=+1234567890
```

### Configuración de WhatsApp Business API
1. Configurar WhatsApp Business API
2. Obtener token de acceso
3. Actualizar .env:
```env
WHATSAPP_API_KEY=tu_api_key
WHATSAPP_PHONE_NUMBER=tu_phone_number
```

## 📊 Datos de Prueba

### Cargar datos de ejemplo
```bash
cd backend
python manage.py loaddata fixtures/sample_data.json
```

### Usuarios de prueba
- **Admin**: admin / admin123
- **Doctor**: doctor@ejemplo.com / doctor123
- **Recepcionista**: recepcion@ejemplo.com / recepcion123
- **Paciente**: paciente@ejemplo.com / paciente123

## 🔧 Scripts de Utilidad

### Script de configuración automática (Windows)
```powershell
.\scripts\setup.ps1
```

### Backup de base de datos
```bash
python manage.py dumpdata > backup.json
```

### Restaurar base de datos
```bash
python manage.py loaddata backup.json
```

### Actualizar dependencias
```bash
# Backend
pip freeze > requirements.txt

# Frontend
npm update
```

## 🐛 Solución de Problemas Comunes

### Error: "No module named 'django'"
```bash
pip install django
```

### Error: "Permission denied" en Linux/macOS
```bash
sudo chown -R $USER:$USER .
```

### Puerto ya en uso
```bash
# Cambiar puerto del backend
python manage.py runserver 8001

# Cambiar puerto del frontend
PORT=3001 npm start
```

### Error de base de datos
```bash
# Resetear migraciones
find . -path "*/migrations/*.py" -not -name "__init__.py" -delete
find . -path "*/migrations/*.pyc" -delete
python manage.py makemigrations
python manage.py migrate
```

## 📱 Acceso al Sistema

Una vez instalado correctamente, puedes acceder a:

### Frontend (Aplicación Principal)
- **URL**: http://localhost:3000
- **Descripción**: Interfaz principal del sistema

### API REST
- **URL**: http://localhost:8000/api/v1/
- **Documentación**: http://localhost:8000/api/docs/
- **Esquema**: http://localhost:8000/api/schema/

### Panel de Administración
- **URL**: http://localhost:8000/admin/
- **Usuario**: admin (creado en el paso 1.6)

## 🚀 Despliegue en Producción

### Variables de entorno para producción
```env
DEBUG=False
ALLOWED_HOSTS=tu-dominio.com
DATABASE_URL=postgresql://user:pass@host:5432/db
REDIS_URL=redis://host:6379/0
SECRET_KEY=tu-secret-key-segura
```

### Comandos de producción
```bash
# Recopilar archivos estáticos
python manage.py collectstatic

# Usar Gunicorn
gunicorn config.wsgi:application

# Usar servidor web (Nginx/Apache)
# Ver archivos de configuración en /docker/
```

## 📞 Soporte

Si encuentras algún problema durante la instalación:

1. Revisa la sección de "Solución de Problemas"
2. Consulta los logs del sistema
3. Crea un issue en el repositorio
4. Contacta al equipo de desarrollo

---

**¡Disfruta usando el Sistema de Gestión de Ortodoncia!** 🎉