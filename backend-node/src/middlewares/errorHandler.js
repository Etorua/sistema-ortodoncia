const { ValidationError } = require('sequelize');

// Middleware para manejo centralizado de errores
const errorHandler = async (ctx, next) => {
  try {
    await next();
  } catch (error) {
    console.error('Error:', error);

    // Error de validación de Sequelize
    if (error instanceof ValidationError) {
      ctx.status = 400;
      ctx.body = {
        error: 'Validation Error',
        message: 'Los datos proporcionados no son válidos',
        details: error.errors.map(err => ({
          field: err.path,
          message: err.message,
          value: err.value
        }))
      };
      return;
    }

    // Error de JWT
    if (error.status === 401) {
      ctx.status = 401;
      ctx.body = {
        error: 'Unauthorized',
        message: 'Token de acceso inválido o expirado'
      };
      return;
    }

    // Error de autorización
    if (error.status === 403) {
      ctx.status = 403;
      ctx.body = {
        error: 'Forbidden',
        message: 'No tienes permisos para realizar esta acción'
      };
      return;
    }

    // Error de recurso no encontrado
    if (error.status === 404) {
      ctx.status = 404;
      ctx.body = {
        error: 'Not Found',
        message: 'El recurso solicitado no fue encontrado'
      };
      return;
    }

    // Error de validación personalizada
    if (error.name === 'ValidationError') {
      ctx.status = 400;
      ctx.body = {
        error: 'Validation Error',
        message: error.message,
        details: error.details || []
      };
      return;
    }

    // Error de base de datos
    if (error.name === 'SequelizeDatabaseError') {
      ctx.status = 500;
      ctx.body = {
        error: 'Database Error',
        message: 'Error en la base de datos'
      };
      return;
    }

    // Error de conexión
    if (error.name === 'SequelizeConnectionError') {
      ctx.status = 503;
      ctx.body = {
        error: 'Service Unavailable',
        message: 'Error de conexión con la base de datos'
      };
      return;
    }

    // Error genérico del servidor
    ctx.status = error.status || 500;
    ctx.body = {
      error: 'Internal Server Error',
      message: process.env.NODE_ENV === 'production' 
        ? 'Error interno del servidor' 
        : error.message,
      ...(process.env.NODE_ENV !== 'production' && { stack: error.stack })
    };
  }
};

module.exports = errorHandler;