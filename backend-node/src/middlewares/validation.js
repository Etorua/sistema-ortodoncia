/**
 * Middleware de validación usando Joi
 * Este middleware valida los datos de entrada de las rutas API
 */

const validate = (schema, property = 'body') => {
  return async (ctx, next) => {
    try {
      const dataToValidate = ctx.request[property];
      
      // Validar los datos usando el esquema proporcionado
      const { error, value } = schema.validate(dataToValidate, {
        abortEarly: false, // Mostrar todos los errores, no solo el primero
        allowUnknown: false, // No permitir campos no definidos en el esquema
        stripUnknown: true // Remover campos no definidos del esquema
      });

      if (error) {
        // Formatear errores de validación
        const validationErrors = error.details.map(detail => ({
          field: detail.path.join('.'),
          message: detail.message,
          value: detail.context?.value
        }));

        ctx.status = 400;
        ctx.body = {
          error: 'Validation Error',
          message: 'Los datos proporcionados no son válidos',
          details: validationErrors,
          timestamp: new Date().toISOString()
        };
        return;
      }

      // Reemplazar los datos originales con los datos validados y sanitizados
      ctx.request[property] = value;
      
      await next();
    } catch (err) {
      console.error('Error en middleware de validación:', err);
      ctx.status = 500;
      ctx.body = {
        error: 'Internal Server Error',
        message: 'Error interno del servidor durante la validación'
      };
    }
  };
};

/**
 * Middleware para validar parámetros de URL (params)
 */
const validateParams = (schema) => {
  return validate(schema, 'params');
};

/**
 * Middleware para validar query parameters
 */
const validateQuery = (schema) => {
  return validate(schema, 'query');
};

/**
 * Middleware para validar headers
 */
const validateHeaders = (schema) => {
  return validate(schema, 'headers');
};

/**
 * Schemas comunes para validación de parámetros
 */
const Joi = require('joi');

const commonSchemas = {
  // Validación para parámetros UUID
  uuidParam: Joi.object({
    id: Joi.string()
      .uuid()
      .required()
      .messages({
        'string.guid': 'El ID debe ser un UUID válido',
        'any.required': 'El ID es requerido'
      })
  }),

  // Validación para parámetros de paginación
  paginationQuery: Joi.object({
    page: Joi.number()
      .integer()
      .min(1)
      .default(1)
      .messages({
        'number.base': 'La página debe ser un número',
        'number.integer': 'La página debe ser un número entero',
        'number.min': 'La página debe ser mayor a 0'
      }),

    limit: Joi.number()
      .integer()
      .min(1)
      .max(100)
      .default(10)
      .messages({
        'number.base': 'El límite debe ser un número',
        'number.integer': 'El límite debe ser un número entero',
        'number.min': 'El límite debe ser mayor a 0',
        'number.max': 'El límite no puede ser mayor a 100'
      }),

    search: Joi.string()
      .max(100)
      .allow('')
      .messages({
        'string.max': 'La búsqueda no puede tener más de 100 caracteres'
      }),

    sortBy: Joi.string()
      .max(50)
      .messages({
        'string.max': 'El campo de ordenamiento no puede tener más de 50 caracteres'
      }),

    sortOrder: Joi.string()
      .valid('asc', 'desc')
      .default('asc')
      .messages({
        'any.only': 'El orden debe ser "asc" o "desc"'
      })
  }),

  // Validación para fechas en query parameters
  dateRangeQuery: Joi.object({
    startDate: Joi.date()
      .iso()
      .messages({
        'date.base': 'La fecha de inicio debe ser una fecha válida',
        'date.format': 'La fecha de inicio debe estar en formato ISO (YYYY-MM-DD)'
      }),

    endDate: Joi.date()
      .iso()
      .min(Joi.ref('startDate'))
      .messages({
        'date.base': 'La fecha de fin debe ser una fecha válida',
        'date.format': 'La fecha de fin debe estar en formato ISO (YYYY-MM-DD)',
        'date.min': 'La fecha de fin debe ser posterior a la fecha de inicio'
      })
  })
};

/**
 * Función helper para crear validadores personalizados
 */
const createCustomValidator = (customSchema) => {
  return validate(customSchema);
};

module.exports = {
  validate,
  validateParams,
  validateQuery,
  validateHeaders,
  commonSchemas,
  createCustomValidator
};