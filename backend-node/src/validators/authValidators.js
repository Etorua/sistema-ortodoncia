const Joi = require('joi');

/**
 * Esquemas de validación para autenticación
 */

// Validación para registro de usuario
const registerSchema = Joi.object({
  username: Joi.string()
    .alphanum()
    .min(3)
    .max(30)
    .required()
    .messages({
      'string.alphanum': 'El nombre de usuario solo puede contener letras y números',
      'string.min': 'El nombre de usuario debe tener al menos 3 caracteres',
      'string.max': 'El nombre de usuario no puede tener más de 30 caracteres',
      'any.required': 'El nombre de usuario es requerido'
    }),

  email: Joi.string()
    .email()
    .required()
    .messages({
      'string.email': 'Debe ser un email válido',
      'any.required': 'El email es requerido'
    }),

  password: Joi.string()
    .min(6)
    .pattern(new RegExp('^(?=.*[a-z])(?=.*[A-Z])(?=.*[0-9])'))
    .required()
    .messages({
      'string.min': 'La contraseña debe tener al menos 6 caracteres',
      'string.pattern.base': 'La contraseña debe contener al menos una mayúscula, una minúscula y un número',
      'any.required': 'La contraseña es requerida'
    }),

  firstName: Joi.string()
    .min(2)
    .max(50)
    .pattern(/^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$/)
    .messages({
      'string.min': 'El nombre debe tener al menos 2 caracteres',
      'string.max': 'El nombre no puede tener más de 50 caracteres',
      'string.pattern.base': 'El nombre solo puede contener letras y espacios'
    }),

  lastName: Joi.string()
    .min(2)
    .max(50)
    .pattern(/^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$/)
    .messages({
      'string.min': 'El apellido debe tener al menos 2 caracteres',
      'string.max': 'El apellido no puede tener más de 50 caracteres',
      'string.pattern.base': 'El apellido solo puede contener letras y espacios'
    }),

  role: Joi.string()
    .valid('admin', 'doctor', 'receptionist', 'patient')
    .default('patient')
    .messages({
      'any.only': 'El rol debe ser: admin, doctor, receptionist o patient'
    }),

  phone: Joi.string()
    .pattern(/^[\d\-\+\(\)\s]+$/)
    .min(10)
    .max(20)
    .messages({
      'string.pattern.base': 'El teléfono solo puede contener números, espacios y símbolos (+, -, (), )',
      'string.min': 'El teléfono debe tener al menos 10 caracteres',
      'string.max': 'El teléfono no puede tener más de 20 caracteres'
    }),

  birthDate: Joi.date()
    .max('now')
    .messages({
      'date.max': 'La fecha de nacimiento no puede ser futura'
    }),

  gender: Joi.string()
    .valid('M', 'F', 'O')
    .messages({
      'any.only': 'El género debe ser M (Masculino), F (Femenino) u O (Otro)'
    })
});

// Validación para login
const loginSchema = Joi.object({
  username: Joi.string()
    .required()
    .messages({
      'any.required': 'El nombre de usuario o email es requerido'
    }),

  password: Joi.string()
    .required()
    .messages({
      'any.required': 'La contraseña es requerida'
    })
});

// Validación para cambio de contraseña
const changePasswordSchema = Joi.object({
  currentPassword: Joi.string()
    .required()
    .messages({
      'any.required': 'La contraseña actual es requerida'
    }),

  newPassword: Joi.string()
    .min(6)
    .pattern(new RegExp('^(?=.*[a-z])(?=.*[A-Z])(?=.*[0-9])'))
    .required()
    .messages({
      'string.min': 'La nueva contraseña debe tener al menos 6 caracteres',
      'string.pattern.base': 'La nueva contraseña debe contener al menos una mayúscula, una minúscula y un número',
      'any.required': 'La nueva contraseña es requerida'
    }),

  confirmPassword: Joi.string()
    .valid(Joi.ref('newPassword'))
    .required()
    .messages({
      'any.only': 'La confirmación de contraseña debe coincidir con la nueva contraseña',
      'any.required': 'La confirmación de contraseña es requerida'
    })
});

// Validación para actualización de perfil
const updateProfileSchema = Joi.object({
  firstName: Joi.string()
    .min(2)
    .max(50)
    .pattern(/^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$/)
    .messages({
      'string.min': 'El nombre debe tener al menos 2 caracteres',
      'string.max': 'El nombre no puede tener más de 50 caracteres',
      'string.pattern.base': 'El nombre solo puede contener letras y espacios'
    }),

  lastName: Joi.string()
    .min(2)
    .max(50)
    .pattern(/^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$/)
    .messages({
      'string.min': 'El apellido debe tener al menos 2 caracteres',
      'string.max': 'El apellido no puede tener más de 50 caracteres',
      'string.pattern.base': 'El apellido solo puede contener letras y espacios'
    }),

  email: Joi.string()
    .email()
    .messages({
      'string.email': 'Debe ser un email válido'
    }),

  phone: Joi.string()
    .pattern(/^[\d\-\+\(\)\s]+$/)
    .min(10)
    .max(20)
    .allow('')
    .messages({
      'string.pattern.base': 'El teléfono solo puede contener números, espacios y símbolos (+, -, (), )',
      'string.min': 'El teléfono debe tener al menos 10 caracteres',
      'string.max': 'El teléfono no puede tener más de 20 caracteres'
    }),

  mobile: Joi.string()
    .pattern(/^[\d\-\+\(\)\s]+$/)
    .min(10)
    .max(20)
    .allow('')
    .messages({
      'string.pattern.base': 'El móvil solo puede contener números, espacios y símbolos (+, -, (), )',
      'string.min': 'El móvil debe tener al menos 10 caracteres',
      'string.max': 'El móvil no puede tener más de 20 caracteres'
    }),

  birthDate: Joi.date()
    .max('now')
    .allow(null)
    .messages({
      'date.max': 'La fecha de nacimiento no puede ser futura'
    }),

  gender: Joi.string()
    .valid('M', 'F', 'O')
    .allow(null)
    .messages({
      'any.only': 'El género debe ser M (Masculino), F (Femenino) u O (Otro)'
    }),

  street: Joi.string()
    .max(200)
    .allow('')
    .messages({
      'string.max': 'La calle no puede tener más de 200 caracteres'
    }),

  neighborhood: Joi.string()
    .max(100)
    .allow('')
    .messages({
      'string.max': 'La colonia no puede tener más de 100 caracteres'
    }),

  city: Joi.string()
    .max(100)
    .allow('')
    .messages({
      'string.max': 'La ciudad no puede tener más de 100 caracteres'
    }),

  state: Joi.string()
    .max(100)
    .allow('')
    .messages({
      'string.max': 'El estado no puede tener más de 100 caracteres'
    }),

  postalCode: Joi.string()
    .pattern(/^\d{5}(-\d{4})?$/)
    .allow('')
    .messages({
      'string.pattern.base': 'El código postal debe tener 5 dígitos (ej: 12345)'
    }),

  country: Joi.string()
    .max(100)
    .allow('')
    .messages({
      'string.max': 'El país no puede tener más de 100 caracteres'
    }),

  language: Joi.string()
    .valid('es', 'en')
    .messages({
      'any.only': 'El idioma debe ser es (español) o en (inglés)'
    }),

  timezone: Joi.string()
    .max(50)
    .messages({
      'string.max': 'La zona horaria no puede tener más de 50 caracteres'
    }),

  receiveNotifications: Joi.boolean()
});

module.exports = {
  registerSchema,
  loginSchema,
  changePasswordSchema,
  updateProfileSchema
};