const winston = require('winston');
const path = require('path');

/**
 * Configuración del sistema de logging con Winston
 */

// Crear directorio de logs si no existe
const fs = require('fs');
const logsDir = path.join(__dirname, '../../logs');
if (!fs.existsSync(logsDir)) {
  fs.mkdirSync(logsDir, { recursive: true });
}

// Formato personalizado para logs
const logFormat = winston.format.combine(
  winston.format.timestamp({
    format: 'YYYY-MM-DD HH:mm:ss'
  }),
  winston.format.errors({ stack: true }),
  winston.format.json(),
  winston.format.prettyPrint()
);

// Formato para consola
const consoleFormat = winston.format.combine(
  winston.format.colorize(),
  winston.format.timestamp({
    format: 'HH:mm:ss'
  }),
  winston.format.printf(({ level, message, timestamp, stack, ...meta }) => {
    let log = `${timestamp} [${level}]: ${message}`;
    
    // Agregar stack trace si es un error
    if (stack) {
      log += `\n${stack}`;
    }
    
    // Agregar metadata si existe
    if (Object.keys(meta).length > 0) {
      log += `\n${JSON.stringify(meta, null, 2)}`;
    }
    
    return log;
  })
);

// Crear logger principal
const logger = winston.createLogger({
  level: process.env.LOG_LEVEL || 'info',
  format: logFormat,
  defaultMeta: {
    service: 'sistema-ortodoncia-api',
    environment: process.env.NODE_ENV || 'development'
  },
  transports: [
    // Log de errores
    new winston.transports.File({
      filename: path.join(logsDir, 'error.log'),
      level: 'error',
      maxsize: 5242880, // 5MB
      maxFiles: 5,
      format: winston.format.combine(
        winston.format.timestamp(),
        winston.format.json()
      )
    }),

    // Log combinado
    new winston.transports.File({
      filename: path.join(logsDir, 'combined.log'),
      maxsize: 5242880, // 5MB
      maxFiles: 5,
      format: winston.format.combine(
        winston.format.timestamp(),
        winston.format.json()
      )
    }),

    // Log de acceso (para requests HTTP)
    new winston.transports.File({
      filename: path.join(logsDir, 'access.log'),
      level: 'http',
      maxsize: 5242880, // 5MB
      maxFiles: 5,
      format: winston.format.combine(
        winston.format.timestamp(),
        winston.format.json()
      )
    })
  ]
});

// Agregar consola en desarrollo
if (process.env.NODE_ENV !== 'production') {
  logger.add(new winston.transports.Console({
    format: consoleFormat,
    level: 'debug'
  }));
}

// Logger para auditoría
const auditLogger = winston.createLogger({
  level: 'info',
  format: logFormat,
  defaultMeta: {
    service: 'audit-log',
    environment: process.env.NODE_ENV || 'development'
  },
  transports: [
    new winston.transports.File({
      filename: path.join(logsDir, 'audit.log'),
      maxsize: 10485760, // 10MB
      maxFiles: 10,
      format: winston.format.combine(
        winston.format.timestamp(),
        winston.format.json()
      )
    })
  ]
});

// Logger para eventos de seguridad
const securityLogger = winston.createLogger({
  level: 'warn',
  format: logFormat,
  defaultMeta: {
    service: 'security-log',
    environment: process.env.NODE_ENV || 'development'
  },
  transports: [
    new winston.transports.File({
      filename: path.join(logsDir, 'security.log'),
      maxsize: 10485760, // 10MB
      maxFiles: 10,
      format: winston.format.combine(
        winston.format.timestamp(),
        winston.format.json()
      )
    })
  ]
});

/**
 * Funciones helper para logging estructurado
 */

// Log de solicitudes HTTP
function logRequest(ctx, responseTime) {
  const logData = {
    method: ctx.method,
    url: ctx.url,
    status: ctx.status,
    responseTime: `${responseTime}ms`,
    userAgent: ctx.get('User-Agent'),
    ip: ctx.ip,
    userId: ctx.state.user?.userId,
    userRole: ctx.state.user?.role
  };

  logger.http('HTTP Request', logData);
}

// Log de autenticación
function logAuth(action, userId, details = {}) {
  auditLogger.info(`Authentication: ${action}`, {
    action,
    userId,
    timestamp: new Date().toISOString(),
    ...details
  });
}

// Log de eventos de seguridad
function logSecurity(event, details = {}) {
  securityLogger.warn(`Security Event: ${event}`, {
    event,
    timestamp: new Date().toISOString(),
    ...details
  });
}

// Log de operaciones CRUD
function logOperation(operation, resource, userId, resourceId = null, changes = {}) {
  auditLogger.info(`Operation: ${operation}`, {
    operation,
    resource,
    userId,
    resourceId,
    changes,
    timestamp: new Date().toISOString()
  });
}

// Log de errores de base de datos
function logDatabaseError(error, query = null) {
  logger.error('Database Error', {
    error: error.message,
    stack: error.stack,
    query,
    timestamp: new Date().toISOString()
  });
}

// Log de errores de validación
function logValidationError(errors, userId = null, endpoint = null) {
  logger.warn('Validation Error', {
    errors,
    userId,
    endpoint,
    timestamp: new Date().toISOString()
  });
}

/**
 * Middleware de logging para Koa
 */
function requestLogger() {
  return async (ctx, next) => {
    const start = Date.now();
    
    try {
      await next();
    } catch (error) {
      // Log de errores durante el request
      logger.error('Request Error', {
        method: ctx.method,
        url: ctx.url,
        status: ctx.status,
        error: error.message,
        stack: error.stack,
        userId: ctx.state.user?.userId,
        userRole: ctx.state.user?.role,
        ip: ctx.ip
      });
      
      throw error;
    } finally {
      const responseTime = Date.now() - start;
      logRequest(ctx, responseTime);
    }
  };
}

/**
 * Stream para integrar con Morgan (si se usa)
 */
const morganStream = {
  write: (message) => {
    logger.http(message.trim());
  }
};

module.exports = {
  logger,
  auditLogger,
  securityLogger,
  logRequest,
  logAuth,
  logSecurity,
  logOperation,
  logDatabaseError,
  logValidationError,
  requestLogger,
  morganStream
};