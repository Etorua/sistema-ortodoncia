# Estructura del Proyecto - Sistema de Ortodoncia

## Organización de Directorios

```
sistema-ortodoncia/
├── README.md
├── docker-compose.yml
├── .env.example
├── .gitignore
├── 
├── backend/                          # API Django REST Framework
│   ├── manage.py
│   ├── requirements.txt
│   ├── config/                       # Configuración principal
│   │   ├── __init__.py
│   │   ├── settings/
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── development.py
│   │   │   ├── production.py
│   │   │   └── testing.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   ├── 
│   ├── apps/                         # Aplicaciones del sistema
│   │   ├── __init__.py
│   │   ├── 
│   │   ├── authentication/           # Autenticación y usuarios
│   │   │   ├── __init__.py
│   │   │   ├── admin.py
│   │   │   ├── apps.py
│   │   │   ├── models.py
│   │   │   ├── serializers.py
│   │   │   ├── views.py
│   │   │   ├── urls.py
│   │   │   ├── permissions.py
│   │   │   └── migrations/
│   │   ├── 
│   │   ├── patients/                 # Gestión de pacientes
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   ├── serializers.py
│   │   │   ├── views.py
│   │   │   ├── urls.py
│   │   │   ├── admin.py
│   │   │   └── migrations/
│   │   ├── 
│   │   ├── appointments/             # Sistema de citas
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   ├── serializers.py
│   │   │   ├── views.py
│   │   │   ├── urls.py
│   │   │   ├── tasks.py              # Tareas de Celery
│   │   │   ├── utils.py              # Utilidades
│   │   │   └── migrations/
│   │   ├── 
│   │   ├── medical_records/          # Historiales clínicos
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   ├── serializers.py
│   │   │   ├── views.py
│   │   │   ├── urls.py
│   │   │   ├── odontogram.py         # Lógica del odontograma
│   │   │   ├── periodontogram.py     # Lógica del periodontograma
│   │   │   └── migrations/
│   │   ├── 
│   │   ├── financial/                # Gestión financiera
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   ├── serializers.py
│   │   │   ├── views.py
│   │   │   ├── urls.py
│   │   │   ├── invoicing.py          # Sistema de facturación
│   │   │   ├── reports.py            # Reportes financieros
│   │   │   └── migrations/
│   │   ├── 
│   │   ├── inventory/                # Control de inventario
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   ├── serializers.py
│   │   │   ├── views.py
│   │   │   ├── urls.py
│   │   │   ├── alerts.py             # Sistema de alertas
│   │   │   └── migrations/
│   │   ├── 
│   │   ├── communications/           # Marketing y comunicación
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   ├── serializers.py
│   │   │   ├── views.py
│   │   │   ├── urls.py
│   │   │   ├── email_service.py      # Servicio de email
│   │   │   ├── sms_service.py        # Servicio de SMS
│   │   │   ├── whatsapp_service.py   # Servicio de WhatsApp
│   │   │   └── migrations/
│   │   ├── 
│   │   └── core/                     # Funcionalidades compartidas
│   │       ├── __init__.py
│   │       ├── models.py             # Modelos base
│   │       ├── permissions.py        # Permisos compartidos
│   │       ├── pagination.py         # Paginación personalizada
│   │       ├── exceptions.py         # Excepciones personalizadas
│   │       └── utils.py              # Utilidades generales
│   ├── 
│   ├── static/                       # Archivos estáticos
│   ├── media/                        # Archivos subidos
│   ├── templates/                    # Templates de email
│   └── locale/                       # Internacionalización
│
├── frontend/                         # Aplicación React
│   ├── package.json
│   ├── tsconfig.json
│   ├── .eslintrc.js
│   ├── public/
│   │   ├── index.html
│   │   ├── favicon.ico
│   │   └── manifest.json
│   ├── 
│   ├── src/
│   │   ├── index.tsx
│   │   ├── App.tsx
│   │   ├── 
│   │   ├── components/               # Componentes reutilizables
│   │   │   ├── common/               # Componentes generales
│   │   │   │   ├── Layout/
│   │   │   │   ├── Navbar/
│   │   │   │   ├── Sidebar/
│   │   │   │   ├── Loading/
│   │   │   │   └── Modal/
│   │   │   ├── 
│   │   │   ├── forms/                # Formularios
│   │   │   │   ├── PatientForm/
│   │   │   │   ├── AppointmentForm/
│   │   │   │   └── TreatmentForm/
│   │   │   ├── 
│   │   │   ├── tables/               # Tablas de datos
│   │   │   │   ├── PatientsTable/
│   │   │   │   ├── AppointmentsTable/
│   │   │   │   └── InvoicesTable/
│   │   │   ├── 
│   │   │   ├── charts/               # Gráficos y reportes
│   │   │   │   ├── FinancialChart/
│   │   │   │   ├── AppointmentsChart/
│   │   │   │   └── InventoryChart/
│   │   │   ├── 
│   │   │   └── medical/              # Componentes médicos
│   │   │       ├── Odontogram/
│   │   │       ├── Periodontogram/
│   │   │       └── MedicalHistory/
│   │   ├── 
│   │   ├── pages/                    # Páginas principales
│   │   │   ├── auth/                 # Autenticación
│   │   │   │   ├── Login.tsx
│   │   │   │   ├── Register.tsx
│   │   │   │   └── ForgotPassword.tsx
│   │   │   ├── 
│   │   │   ├── dashboard/            # Dashboard principal
│   │   │   │   ├── Dashboard.tsx
│   │   │   │   └── widgets/
│   │   │   ├── 
│   │   │   ├── patients/             # Gestión de pacientes
│   │   │   │   ├── PatientsList.tsx
│   │   │   │   ├── PatientDetail.tsx
│   │   │   │   └── PatientProfile.tsx
│   │   │   ├── 
│   │   │   ├── appointments/         # Gestión de citas
│   │   │   │   ├── Calendar.tsx
│   │   │   │   ├── AppointmentsList.tsx
│   │   │   │   └── ScheduleSettings.tsx
│   │   │   ├── 
│   │   │   ├── medical/              # Historiales clínicos
│   │   │   │   ├── MedicalRecords.tsx
│   │   │   │   ├── TreatmentPlan.tsx
│   │   │   │   └── ConsentForms.tsx
│   │   │   ├── 
│   │   │   ├── financial/            # Gestión financiera
│   │   │   │   ├── Billing.tsx
│   │   │   │   ├── Invoices.tsx
│   │   │   │   ├── Reports.tsx
│   │   │   │   └── Budgets.tsx
│   │   │   ├── 
│   │   │   ├── inventory/            # Control de inventario
│   │   │   │   ├── InventoryList.tsx
│   │   │   │   ├── StockAlerts.tsx
│   │   │   │   └── Suppliers.tsx
│   │   │   ├── 
│   │   │   ├── communications/       # Marketing y comunicación
│   │   │   │   ├── Campaigns.tsx
│   │   │   │   ├── Messages.tsx
│   │   │   │   └── Loyalty.tsx
│   │   │   ├── 
│   │   │   └── settings/             # Configuraciones
│   │   │       ├── Profile.tsx
│   │   │       ├── Clinic.tsx
│   │   │       └── System.tsx
│   │   ├── 
│   │   ├── services/                 # Servicios API
│   │   │   ├── api.ts                # Cliente HTTP base
│   │   │   ├── auth.service.ts
│   │   │   ├── patients.service.ts
│   │   │   ├── appointments.service.ts
│   │   │   ├── medical.service.ts
│   │   │   ├── financial.service.ts
│   │   │   ├── inventory.service.ts
│   │   │   └── communications.service.ts
│   │   ├── 
│   │   ├── hooks/                    # Custom hooks
│   │   │   ├── useAuth.ts
│   │   │   ├── useApi.ts
│   │   │   ├── useLocalStorage.ts
│   │   │   └── useWebSocket.ts
│   │   ├── 
│   │   ├── context/                  # Context providers
│   │   │   ├── AuthContext.tsx
│   │   │   ├── ThemeContext.tsx
│   │   │   └── NotificationContext.tsx
│   │   ├── 
│   │   ├── utils/                    # Utilidades
│   │   │   ├── constants.ts
│   │   │   ├── helpers.ts
│   │   │   ├── validators.ts
│   │   │   └── formatters.ts
│   │   ├── 
│   │   ├── types/                    # Tipos TypeScript
│   │   │   ├── auth.types.ts
│   │   │   ├── patient.types.ts
│   │   │   ├── appointment.types.ts
│   │   │   └── common.types.ts
│   │   ├── 
│   │   └── styles/                   # Estilos globales
│   │       ├── globals.css
│   │       ├── theme.ts
│   │       └── components/
│   └── 
│   └── build/                        # Archivos de producción
│
├── database/                         # Scripts de base de datos
│   ├── migrations/
│   ├── seeders/
│   ├── backups/
│   └── schema.sql
│
├── docs/                            # Documentación
│   ├── api/
│   ├── deployment/
│   ├── user-manual/
│   └── development/
│
├── scripts/                         # Scripts de automatización
│   ├── deploy.sh
│   ├── backup.sh
│   ├── setup.sh
│   └── test.sh
│
└── docker/                          # Configuración Docker
    ├── Dockerfile.backend
    ├── Dockerfile.frontend
    ├── nginx.conf
    └── docker-compose.override.yml
```

## Descripción de Módulos

### Backend (Django REST Framework)

#### apps/authentication/
- Autenticación JWT
- Gestión de usuarios y roles
- Permisos personalizados
- Registro y login

#### apps/patients/
- Registro de pacientes
- Información personal y médica
- Historial de contacto
- Datos de emergencia

#### apps/appointments/
- Agendamiento de citas
- Calendario interactivo
- Recordatorios automáticos
- Gestión de horarios

#### apps/medical_records/
- Expediente clínico digital
- Odontograma interactivo
- Periodontograma
- Consentimientos informados
- Registro de tratamientos

#### apps/financial/
- Facturación electrónica
- Presupuestos y cotizaciones
- Control de pagos
- Reportes financieros
- Gestión de proveedores

#### apps/inventory/
- Control de stock
- Alertas de inventario
- Registro de consumo
- Gestión de proveedores
- Códigos de barras

#### apps/communications/
- Campañas de email
- Mensajes SMS
- Integración WhatsApp
- Programa de fidelización
- Encuestas de satisfacción

### Frontend (React + TypeScript)

#### Componentes Principales
- Dashboard ejecutivo
- Calendario de citas
- Gestión de pacientes
- Historiales clínicos
- Facturación y reportes
- Control de inventario
- Herramientas de comunicación

#### Funcionalidades Especiales
- Odontograma SVG interactivo
- Periodontograma digital
- Firma electrónica
- Reportes con gráficos
- Notificaciones en tiempo real
- Responsive design

## Tecnologías y Librerías

### Backend
- Django 4.2+
- Django REST Framework
- PostgreSQL
- Redis
- Celery
- JWT Authentication
- WhatsApp Business API
- SendGrid/Amazon SES
- Twilio SMS

### Frontend
- React 18+
- TypeScript
- Material-UI / Ant Design
- React Router DOM
- Axios
- Chart.js / Recharts
- React Hook Form
- React Query / SWR
- Socket.io Client

### DevOps
- Docker & Docker Compose
- Nginx
- GitHub Actions
- AWS / Digital Ocean
- PostgreSQL
- Redis