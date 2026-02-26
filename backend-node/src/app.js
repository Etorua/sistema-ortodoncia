require('dotenv').config();
const Koa = require('koa');
const cors = require('koa-cors');
const helmet = require('koa-helmet');
const bodyParser = require('koa-bodyparser');
const jwt = require('koa-jwt');
const serve = require('koa-static');
const path = require('path');
const os = require('os');

// Importar sistema de logging
const { logger, requestLogger } = require('./utils/logger');
const { errorLogger, securityEventLogger, performanceLogger } = require('./middlewares/errorLogger');

// Importar rutas
const authRoutes = require('./routes/auth');
const userRoutes = require('./routes/users');
const patientRoutes = require('./routes/patients');
const appointmentRoutes = require('./routes/appointments');
const medicalRecordRoutes = require('./routes/medicalRecords');
const periodontogramRoutes = require('./routes/periodontograms');

// Importar middlewares personalizados
const errorHandler = require('./middlewares/errorHandler');
const { setupDatabase } = require('./config/database');

const app = new Koa();

// Función para obtener la IP local
function getLocalIP() {
  const interfaces = os.networkInterfaces();
  for (const name of Object.keys(interfaces)) {
    for (const interface of interfaces[name]) {
      // Buscar IPv4 no loopback
      if (interface.family === 'IPv4' && !interface.internal) {
        return interface.address;
      }
    }
  }
  return 'localhost';
}

// Configurar middlewares globales
app.use(errorLogger()); // Manejo avanzado de errores con logging
app.use(performanceLogger()); // Logging de performance
app.use(requestLogger()); // Logging de requests HTTP
app.use(securityEventLogger()); // Logging de eventos de seguridad
app.use(errorHandler);
app.use(helmet());

// Servir archivos estáticos (ANTES del JWT middleware)
app.use(serve(path.join(__dirname, '../public'), {
  index: false, // No servir index.html automáticamente
  gzip: true
}));

app.use(cors({
  origin: function (ctx) {
    // Permitir acceso desde localhost, IPs locales y configuración de entorno
    const allowedOrigins = [
      'http://localhost:3000',
      'http://localhost:3001', 
      'http://127.0.0.1:3000',
      'http://127.0.0.1:3001'
    ];
    
    // Agregar IP local automáticamente
    const localIP = getLocalIP();
    allowedOrigins.push(`http://${localIP}:3000`);
    allowedOrigins.push(`http://${localIP}:3001`);
    
    // Agregar orígenes configurados en variables de entorno
    if (process.env.CORS_ORIGIN) {
      allowedOrigins.push(...process.env.CORS_ORIGIN.split(','));
    }
    
    const requestOrigin = ctx.get('Origin');
    
    // En desarrollo, permitir cualquier origen local (192.168.x.x, 10.x.x.x, etc.)
    if (process.env.NODE_ENV === 'development') {
      if (!requestOrigin || 
          allowedOrigins.includes(requestOrigin) ||
          /^http:\/\/(localhost|127\.0\.0\.1|192\.168\.\d+\.\d+|10\.\d+\.\d+\.\d+|172\.(1[6-9]|2\d|3[01])\.\d+\.\d+):\d+$/.test(requestOrigin)) {
        return requestOrigin || '*';
      }
    }
    
    return allowedOrigins.includes(requestOrigin) ? requestOrigin : false;
  },
  credentials: true
}));
app.use(bodyParser({
  jsonLimit: '10mb',
  formLimit: '10mb',
  textLimit: '10mb'
}));

// Configurar JWT middleware (excluir rutas públicas)
app.use(jwt({ 
  secret: process.env.JWT_SECRET,
  algorithms: ['HS256']
}).unless({ 
  path: [
    /^\/api\/auth\/login/,
    /^\/api\/auth\/register/,
    /^\/api\/health/,
    /^\/api\/docs/,
    /^\/test-login\.html$/,
    /^\/$/,
    /^\/favicon\.ico$/,
    /^\/.*\.css$/,
    /^\/.*\.js$/,
    /^\/.*\.png$/,
    /^\/.*\.jpg$/,
    /^\/.*\.jpeg$/,
    /^\/.*\.gif$/,
    /^\/.*\.ico$/
  ] 
}));

// Configurar rutas
app.use(authRoutes.routes()).use(authRoutes.allowedMethods());
app.use(userRoutes.routes()).use(userRoutes.allowedMethods());
app.use(patientRoutes.routes()).use(patientRoutes.allowedMethods());
app.use(appointmentRoutes.routes()).use(appointmentRoutes.allowedMethods());
app.use(medicalRecordRoutes.routes()).use(medicalRecordRoutes.allowedMethods());
app.use(periodontogramRoutes.routes()).use(periodontogramRoutes.allowedMethods());

// Ruta de bienvenida y health check
const Router = require('koa-router');
const healthRouter = new Router();

// Ruta de bienvenida
healthRouter.get('/', async (ctx) => {
  const localIP = getLocalIP();
  ctx.type = 'html';
  ctx.body = `
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Sistema Ortodoncia API</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 600px; margin: 50px auto; padding: 20px; text-align: center; }
            .status { background: #d4edda; padding: 20px; border-radius: 8px; margin: 20px 0; }
            .links { margin: 20px 0; }
            .links a { display: inline-block; margin: 10px; padding: 10px 20px; background: #007bff; color: white; text-decoration: none; border-radius: 4px; }
            .links a:hover { background: #0056b3; }
        </style>
    </head>
    <body>
        <h1>🦷 Sistema Ortodoncia API</h1>
        <div class="status">
            <h2>✅ Servidor funcionando correctamente</h2>
            <p><strong>Estado:</strong> Online</p>
            <p><strong>Versión:</strong> ${process.env.npm_package_version || '1.0.0'}</p>
            <p><strong>Ambiente:</strong> ${process.env.NODE_ENV || 'development'}</p>
        </div>
        <div class="links">
            <a href="/api/health">Health Check</a>
            <a href="/test-login.html">Página de Pruebas</a>
        </div>
        <p><strong>Acceso desde red:</strong> http://${localIP}:${process.env.PORT || 3001}</p>
    </body>
    </html>
  `;
});

healthRouter.get('/api/health', async (ctx) => {
  const localIP = getLocalIP();
  ctx.body = {
    status: 'OK',
    timestamp: new Date().toISOString(),
    version: process.env.npm_package_version || '1.0.0',
    environment: process.env.NODE_ENV || 'development',
    server: {
      host: process.env.HOST || '0.0.0.0',
      port: process.env.PORT || 3001,
      localIP: localIP,
      accessUrls: {
        localhost: `http://localhost:${process.env.PORT || 3001}`,
        network: `http://${localIP}:${process.env.PORT || 3001}`
      }
    }
  };
});

app.use(healthRouter.routes()).use(healthRouter.allowedMethods());

// Configurar puerto y host
const PORT = process.env.PORT || 3001;
const HOST = process.env.HOST || '0.0.0.0'; // Permitir acceso desde cualquier IP

// Inicializar servidor
async function startServer() {
  try {
    // Configurar base de datos
    await setupDatabase();
    logger.info('Base de datos configurada correctamente');
    
    // Iniciar servidor
    app.listen(PORT, HOST, () => {
      const localIP = getLocalIP();
      logger.info(`Servidor iniciado en ${HOST}:${PORT}`, {
        host: HOST,
        port: PORT,
        environment: process.env.NODE_ENV || 'development',
        localAccess: `http://localhost:${PORT}/api/health`,
        networkAccess: `http://${localIP}:${PORT}/api/health`,
        testPage: `http://${localIP}:${PORT}/test-login.html`
      });
      
      console.log('\n🚀 Servidor Sistema Ortodoncia');
      console.log(`📍 Local: http://localhost:${PORT}/api/health`);
      console.log(`🌐 Red: http://${localIP}:${PORT}/api/health`);
      console.log(`🧪 Test: http://${localIP}:${PORT}/test-login.html`);
      console.log(`📱 IP: ${localIP}`);
    });
  } catch (error) {
    logger.error('Error al iniciar el servidor', { error: error.message, stack: error.stack });
    process.exit(1);
  }
}

// Manejo de errores no capturados
process.on('uncaughtException', (err) => {
  logger.error('Uncaught Exception', { error: err.message, stack: err.stack });
  process.exit(1);
});

process.on('unhandledRejection', (reason, promise) => {
  logger.error('Unhandled Rejection', { 
    reason: reason instanceof Error ? reason.message : reason,
    stack: reason instanceof Error ? reason.stack : undefined,
    promise: promise.toString()
  });
  process.exit(1);
});

// Manejo graceful de shutdown
process.on('SIGTERM', () => {
  logger.info('Received SIGTERM, shutting down gracefully');
  process.exit(0);
});

process.on('SIGINT', () => {
  logger.info('Received SIGINT, shutting down gracefully');
  process.exit(0);
});

// Iniciar aplicación
if (require.main === module) {
  startServer();
}

module.exports = app;