# Sistema de Gestión de Ortodoncia 🦷

Sistema integral de gestión para clínicas de ortodoncia con funcionalidades completas para administración, citas, historiales clínicos, facturación e inventario.

## 🚀 Características Principales

### 📅 Gestión de Citas y Agenda
- ✅ Agendamiento online para pacientes
- ✅ Agenda digital interconectada en tiempo real
- ✅ Recordatorios automáticos (SMS, WhatsApp, Email)
- ✅ Gestión de horarios y especialidades

### 📁 Historial Clínico Digital
- ✅ Expediente clínico electrónico completo
- ✅ Odontograma digital interactivo
- ✅ Periodontograma especializado
- ✅ Consentimientos informados digitales
- ✅ Registro detallado de sesiones

### 💰 Gestión Financiera y Administrativa
- ✅ Facturación electrónica y cobranza
- ✅ Presupuestos detallados y seguimiento
- ✅ Reportes financieros avanzados
- ✅ Gestión de proveedores y gastos

### 📦 Control de Inventario
- ✅ Inventario en tiempo real
- ✅ Alertas de stock mínimo
- ✅ Registro de consumo por tratamiento

### 🧑‍🤝‍🧑 Marketing y Comunicación
- ✅ Herramientas de comunicación masiva
- ✅ Módulo de fidelización de pacientes
- ✅ Cumplimiento RGPD y seguridad de datos

## 🏗️ Arquitectura del Sistema

```
sistema-ortodoncia/
├── backend/                 # Django REST API
│   ├── apps/
│   │   ├── authentication/
│   │   ├── patients/
│   │   ├── appointments/
│   │   ├── medical_records/
│   │   ├── financial/
│   │   ├── inventory/
│   │   └── communications/
│   └── config/
├── frontend/               # React Application
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── utils/
└── database/              # PostgreSQL Schema
```

## 🛠️ Tecnologías Utilizadas

### Backend
- **Python 3.11+**
- **Django 4.2+**
- **Django REST Framework**
- **PostgreSQL**
- **Redis** (para cache y tareas asíncronas)
- **Celery** (tareas en segundo plano)

### Frontend
- **React 18+**
- **TypeScript**
- **Material-UI / Ant Design**
- **React Router**
- **Axios** (HTTP client)
- **Chart.js** (gráficos y reportes)

### Infraestructura
- **Docker** (contenedorización)
- **Nginx** (servidor web)
- **JWT** (autenticación)
- **WhatsApp API / SMS Gateway**

## 📋 Requisitos del Sistema

- Python 3.11+
- Node.js 18+
- PostgreSQL 14+
- Redis 6+
- Docker (opcional)

## 🚀 Instalación y Configuración

### 1. Clonar el repositorio
```bash
git clone [repository-url]
cd sistema-ortodoncia
```

### 2. Configurar Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

### 3. Configurar Frontend
```bash
cd frontend
npm install
npm start
```

### 4. Configurar Base de Datos
```bash
# Crear base de datos PostgreSQL
createdb sistema_ortodoncia
python manage.py migrate
python manage.py loaddata initial_data.json
```

## 🔧 Configuración de Entorno

Crear archivo `.env` en el directorio backend:

```env
DEBUG=True
SECRET_KEY=your-secret-key
DATABASE_URL=postgresql://user:password@localhost:5432/sistema_ortodoncia
REDIS_URL=redis://localhost:6379/0
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
WHATSAPP_API_KEY=your-whatsapp-api-key
SMS_API_KEY=your-sms-api-key
```

## 👥 Roles de Usuario

1. **Administrador**: Acceso completo al sistema
2. **Doctor**: Gestión de pacientes, citas y tratamientos
3. **Recepcionista**: Gestión de citas y facturación
4. **Paciente**: Agendamiento y consulta de información personal

## 📱 Funcionalidades por Módulo

### Gestión de Citas
- Calendario interactivo
- Disponibilidad en tiempo real
- Notificaciones automáticas
- Gestión de salas y equipos

### Historial Clínico
- Odontograma SVG interactivo
- Registro fotográfico
- Plantillas de tratamientos
- Firmas digitales

### Facturación
- Facturación electrónica
- Múltiples formas de pago
- Planes de financiamiento
- Reportes fiscales

### Inventario
- Código de barras
- Proveedores y cotizaciones
- Consumo por tratamiento
- Alertas inteligentes

## 🔒 Seguridad y RGPD

- Encriptación de datos sensibles
- Auditoría completa de accesos
- Consentimientos digitales
- Backup automático
- Política de retención de datos

## 📊 Reportes y Analytics

- Dashboard ejecutivo
- Métricas de rendimiento
- Análisis financiero
- Estadísticas de pacientes
- Reportes personalizables

## 🤝 Contribución

1. Fork el proyecto
2. Crear rama feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit cambios (`git commit -am 'Add nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Crear Pull Request

## 📄 Licencia

Este proyecto está licenciado bajo MIT License - ver el archivo [LICENSE](LICENSE) para detalles.

## 🆘 Soporte

Para soporte técnico, contactar:
- Email: soporte@sistema-ortodoncia.com
- Teléfono: +1 (555) 123-4567
- Documentación: https://docs.sistema-ortodoncia.com

---

**Desarrollado con ❤️ para la comunidad odontológica**