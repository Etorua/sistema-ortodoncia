# Sistema de Ortodoncia MDA - Backend Node.js

Backend API desarrollado con Node.js, Koa.js, Sequelize y PostgreSQL para el sistema de gestión de clínica de ortodoncia.

## 🚀 Tecnologías

- **Node.js** - Runtime de JavaScript
- **Koa.js** - Framework web moderno y minimalista
- **Sequelize** - ORM para base de datos
- **PostgreSQL** - Base de datos relacional
- **JWT** - Autenticación basada en tokens
- **bcryptjs** - Encriptación de contraseñas

## 📋 Prerrequisitos

- Node.js >= 16.0.0
- PostgreSQL >= 12
- npm o yarn

## 🛠️ Instalación

### 1. Clonar y configurar

```bash
# Navegar al directorio del backend
cd backend-node

# Instalar dependencias
npm install

# Copiar archivo de configuración
cp .env.example .env
```

### 2. Configurar base de datos

Edita el archivo `.env` con tus credenciales de PostgreSQL:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=sistema_ortodoncia
DB_USER=postgres
DB_PASSWORD=tu_password

JWT_SECRET=tu-clave-secreta-muy-segura
PORT=3000
```

### 3. Crear base de datos

```bash
# Crear base de datos (asegúrate de que PostgreSQL esté corriendo)
createdb sistema_ortodoncia

# O usando psql
psql -U postgres -c "CREATE DATABASE sistema_ortodoncia;"
```

### 4. Ejecutar instalación

```bash
# Instalar y configurar la base de datos con datos iniciales
node install.js
```

### 5. Iniciar servidor

```bash
# Modo desarrollo (con recarga automática)
npm run dev

# Modo producción
npm start
```

## 🌐 Endpoints API

### Autenticación
- `POST /api/auth/register` - Registrar usuario
- `POST /api/auth/login` - Iniciar sesión
- `GET /api/auth/me` - Obtener perfil actual
- `PUT /api/auth/profile` - Actualizar perfil
- `PUT /api/auth/change-password` - Cambiar contraseña
- `POST /api/auth/logout` - Cerrar sesión

### Usuarios
- `GET /api/users` - Listar usuarios (solo admin)
- `GET /api/users/:id` - Obtener usuario por ID
- `POST /api/users` - Crear usuario (solo admin)
- `PUT /api/users/:id` - Actualizar usuario
- `DELETE /api/users/:id` - Eliminar usuario (solo admin)

### Pacientes
- `GET /api/patients` - Listar pacientes
- `GET /api/patients/:id` - Obtener paciente por ID
- `POST /api/patients` - Crear paciente
- `PUT /api/patients/:id` - Actualizar paciente
- `DELETE /api/patients/:id` - Eliminar paciente
- `GET /api/patients/search/:query` - Buscar pacientes

### Citas
- `GET /api/appointments` - Listar citas
- `GET /api/appointments/:id` - Obtener cita por ID
- `POST /api/appointments` - Crear cita
- `PUT /api/appointments/:id` - Actualizar cita
- `DELETE /api/appointments/:id` - Eliminar cita

### Registros Médicos
- `GET /api/medical-records` - Listar registros médicos
- `POST /api/medical-records` - Crear registro médico

### Periodontogramas
- `GET /api/periodontograms` - Listar periodontogramas
- `POST /api/periodontograms` - Crear periodontograma

## 🔐 Autenticación

La API utiliza JWT (JSON Web Tokens) para autenticación. Incluye el token en el header:

```
Authorization: Bearer tu_jwt_token_aqui
```

## 👥 Usuarios por Defecto

Después de la instalación, se crean estos usuarios:

### Administrador
- **Username:** admin
- **Password:** admin123
- **Email:** admin@mda-ortodoncia.com

### Doctor
- **Username:** dr.lopez
- **Password:** doctor123
- **Email:** dr.lopez@mda-ortodoncia.com

### Paciente
- **Username:** paciente.demo
- **Password:** patient123
- **Email:** paciente@example.com

## 🏥 Health Check

Verifica que el servidor esté funcionando:

```bash
curl http://localhost:3000/api/health
```

## 📚 Estructura del Proyecto

```
src/
├── app.js                 # Aplicación principal
├── config/
│   └── database.js        # Configuración de base de datos
├── controllers/           # Controladores de negocio
├── middlewares/           # Middlewares personalizados
├── models/               # Modelos de Sequelize
├── routes/               # Definición de rutas
└── utils/                # Utilidades
```

## 🔧 Scripts Disponibles

```bash
npm start          # Iniciar en producción
npm run dev        # Iniciar en desarrollo
npm test           # Ejecutar pruebas
npm run migrate    # Ejecutar migraciones
npm run seed       # Ejecutar seeders
```

## 🛡️ Seguridad

- Contraseñas encriptadas con bcrypt
- Validación de entrada con Joi
- Protección CORS configurada
- Headers de seguridad con Helmet
- Rate limiting (recomendado para producción)

## 📝 Variables de Entorno

| Variable | Descripción | Ejemplo |
|----------|-------------|---------|
| `DB_HOST` | Host de PostgreSQL | localhost |
| `DB_PORT` | Puerto de PostgreSQL | 5432 |
| `DB_NAME` | Nombre de la base de datos | sistema_ortodoncia |
| `DB_USER` | Usuario de PostgreSQL | postgres |
| `DB_PASSWORD` | Contraseña de PostgreSQL | password |
| `JWT_SECRET` | Clave secreta para JWT | mi-clave-super-secreta |
| `JWT_EXPIRES_IN` | Tiempo de expiración del token | 24h |
| `PORT` | Puerto del servidor | 3000 |
| `NODE_ENV` | Entorno de ejecución | development |

## 🚀 Despliegue

### Docker (Recomendado)

```bash
# Construir imagen
docker build -t sistema-ortodoncia-api .

# Ejecutar contenedor
docker run -p 3000:3000 --env-file .env sistema-ortodoncia-api
```

### Heroku

```bash
# Configurar Heroku PostgreSQL
heroku addons:create heroku-postgresql:hobby-dev

# Configurar variables de entorno
heroku config:set JWT_SECRET=tu-clave-secreta

# Desplegar
git push heroku main
```

## 🐛 Resolución de Problemas

### Error de conexión a PostgreSQL
- Verifica que PostgreSQL esté corriendo
- Confirma las credenciales en `.env`
- Asegúrate de que la base de datos existe

### Error de JWT
- Verifica que `JWT_SECRET` esté configurado
- Confirma que el token no haya expirado

### Error de permisos
- Verifica el rol del usuario
- Confirma que el endpoint requiere autenticación

## 📞 Soporte

Para soporte técnico o preguntas sobre la implementación, contacta al equipo de desarrollo.

## 📄 Licencia

Este proyecto está bajo la Licencia MIT.