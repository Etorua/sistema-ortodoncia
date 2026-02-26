const { logger, logSecurity, logDatabaseError } = require('../utils/logger');

/**
 * Middleware de manejo de errores con logging estructurado
 */
const errorLogger = () => {
  return async (ctx, next) => {
    try {
      await next();
    } catch (error) {
      // Determinar el tipo de error y su nivel de severidad
      const errorType = getErrorType(error);
      const severity = getErrorSeverity(error);
      
      // Crear objeto de contexto del error
      const errorContext = {
        type: errorType,
        severity,
        message: error.message,
        stack: error.stack,
        status: error.status || error.statusCode || 500,
        method: ctx.method,
        url: ctx.url,
        userAgent: ctx.get('User-Agent'),
        ip: ctx.ip,
        userId: ctx.state.user?.userId,
        userRole: ctx.state.user?.role,
        timestamp: new Date().toISOString(),
        headers: sanitizeHeaders(ctx.headers),
        body: sanitizeBody(ctx.request.body)
      };

      // Log según el tipo de error
      switch (errorType) {
        case 'AUTHENTICATION_ERROR':
        case 'AUTHORIZATION_ERROR':
          logSecurity(`${errorType}: ${error.message}`, {
            ...errorContext,
            attemptedAction: ctx.url,
            source: ctx.ip
          });
          break;

        case 'DATABASE_ERROR':
          logDatabaseError(error, {
            context: errorContext,
            query: error.sql || null
          });
          break;

        case 'VALIDATION_ERROR':
          logger.warn('Validation Error', errorContext);
          break;

        case 'BUSINESS_LOGIC_ERROR':
          logger.warn('Business Logic Error', errorContext);
          break;

        case 'SYSTEM_ERROR':
        default:
          logger.error('System Error', errorContext);
          break;
      }

      // Configurar respuesta del error
      ctx.status = errorContext.status;
      
      // Preparar respuesta según el entorno
      if (process.env.NODE_ENV === 'production') {
        ctx.body = {
          error: true,
          message: getPublicErrorMessage(error),
          code: error.code || 'INTERNAL_ERROR',
          timestamp: errorContext.timestamp
        };
      } else {
        ctx.body = {
          error: true,
          message: error.message,
          code: error.code || 'INTERNAL_ERROR',
          stack: error.stack,
          context: errorContext,
          timestamp: errorContext.timestamp
        };
      }

      // Emitir evento de error para monitoreo
      ctx.app.emit('error', error, ctx);
    }
  };
};

/**
 * Determinar el tipo de error
 */
function getErrorType(error) {
  // Errores de autenticación
  if (error.message?.includes('Unauthorized') || 
      error.message?.includes('Invalid token') ||
      error.message?.includes('Token expired')) {
    return 'AUTHENTICATION_ERROR';
  }

  // Errores de autorización
  if (error.message?.includes('Forbidden') || 
      error.message?.includes('Access denied') ||
      error.message?.includes('Permission denied')) {
    return 'AUTHORIZATION_ERROR';
  }

  // Errores de base de datos
  if (error.name === 'SequelizeError' || 
      error.name?.startsWith('Sequelize') ||
      error.code?.includes('ER_')) {
    return 'DATABASE_ERROR';
  }

  // Errores de validación
  if (error.name === 'ValidationError' ||
      error.message?.includes('validation') ||
      error.isJoi) {
    return 'VALIDATION_ERROR';
  }

  // Errores de lógica de negocio
  if (error.status >= 400 && error.status < 500) {
    return 'BUSINESS_LOGIC_ERROR';
  }

  // Errores del sistema
  return 'SYSTEM_ERROR';
}

/**
 * Determinar la severidad del error
 */
function getErrorSeverity(error) {
  const status = error.status || error.statusCode || 500;

  if (status >= 500) return 'critical';
  if (status >= 400) return 'warning';
  return 'info';
}

/**
 * Obtener mensaje público del error (sin información sensible)
 */
function getPublicErrorMessage(error) {
  const status = error.status || error.statusCode || 500;

  switch (status) {
    case 400:
      return 'Solicitud inválida';
    case 401:
      return 'No autorizado';
    case 403:
      return 'Acceso denegado';
    case 404:
      return 'Recurso no encontrado';
    case 409:
      return 'Conflicto con el estado actual del recurso';
    case 422:
      return 'Datos de entrada inválidos';
    case 429:
      return 'Demasiadas solicitudes';
    case 500:
    default:
      return 'Error interno del servidor';
  }
}

/**
 * Sanitizar headers para logging (remover información sensible)
 */
function sanitizeHeaders(headers) {
  const sanitized = { ...headers };
  
  // Remover headers sensibles
  delete sanitized.authorization;
  delete sanitized.cookie;
  delete sanitized['x-api-key'];
  
  return sanitized;
}

/**
 * Sanitizar body para logging (remover información sensible)
 */
function sanitizeBody(body) {
  if (!body || typeof body !== 'object') {
    return body;
  }

  const sanitized = { ...body };
  
  // Remover campos sensibles
  if (sanitized.password) sanitized.password = '[REDACTED]';
  if (sanitized.currentPassword) sanitized.currentPassword = '[REDACTED]';
  if (sanitized.newPassword) sanitized.newPassword = '[REDACTED]';
  if (sanitized.confirmPassword) sanitized.confirmPassword = '[REDACTED]';
  if (sanitized.token) sanitized.token = '[REDACTED]';
  
  return sanitized;
}

/**
 * Middleware para logging de eventos de seguridad específicos
 */
const securityEventLogger = () => {
  return async (ctx, next) => {
    // Log de intentos de acceso a endpoints sensibles
    const sensitiveEndpoints = [
      '/auth/login',
      '/auth/register',
      '/auth/change-password',
      '/users',
      '/admin'
    ];

    const isSensitive = sensitiveEndpoints.some(endpoint => 
      ctx.url.startsWith(endpoint)
    );

    if (isSensitive) {
      logSecurity('Sensitive endpoint access', {
        endpoint: ctx.url,
        method: ctx.method,
        ip: ctx.ip,
        userAgent: ctx.get('User-Agent'),
        userId: ctx.state.user?.userId,
        timestamp: new Date().toISOString()
      });
    }

    await next();
  };
};

/**
 * Middleware para logging de performance
 */
const performanceLogger = () => {
  return async (ctx, next) => {
    const start = Date.now();
    
    await next();
    
    const duration = Date.now() - start;
    
    // Log de requests lentos (más de 1 segundo)
    if (duration > 1000) {
      logger.warn('Slow Request', {
        method: ctx.method,
        url: ctx.url,
        duration: `${duration}ms`,
        status: ctx.status,
        userId: ctx.state.user?.userId,
        timestamp: new Date().toISOString()
      });
    }
  };
};

module.exports = {
  errorLogger,
  securityEventLogger,
  performanceLogger
};