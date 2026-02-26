const Joi = require('joi');

/**
 * Esquemas de validación para pacientes
 */

// Validación para crear paciente
const createPatientSchema = Joi.object({
  userId: Joi.string()
    .uuid()
    .messages({
      'string.guid': 'El ID de usuario debe ser un UUID válido'
    }),

  firstName: Joi.string()
    .min(2)
    .max(100)
    .pattern(/^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$/)
    .required()
    .messages({
      'string.min': 'El nombre debe tener al menos 2 caracteres',
      'string.max': 'El nombre no puede tener más de 100 caracteres',
      'string.pattern.base': 'El nombre solo puede contener letras y espacios',
      'any.required': 'El nombre es requerido'
    }),

  lastName: Joi.string()
    .min(2)
    .max(100)
    .pattern(/^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$/)
    .required()
    .messages({
      'string.min': 'El apellido debe tener al menos 2 caracteres',
      'string.max': 'El apellido no puede tener más de 100 caracteres',
      'string.pattern.base': 'El apellido solo puede contener letras y espacios',
      'any.required': 'El apellido es requerido'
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
    }),

  bloodType: Joi.string()
    .valid('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-')
    .messages({
      'any.only': 'El tipo de sangre debe ser: A+, A-, B+, B-, AB+, AB-, O+, O-'
    }),

  allergies: Joi.string()
    .max(1000)
    .allow('')
    .messages({
      'string.max': 'Las alergias no pueden tener más de 1000 caracteres'
    }),

  chronicDiseases: Joi.string()
    .max(1000)
    .allow('')
    .messages({
      'string.max': 'Las enfermedades crónicas no pueden tener más de 1000 caracteres'
    }),

  currentMedications: Joi.string()
    .max(1000)
    .allow('')
    .messages({
      'string.max': 'Los medicamentos actuales no pueden tener más de 1000 caracteres'
    }),

  emergencyContactName: Joi.string()
    .min(2)
    .max(200)
    .pattern(/^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$/)
    .messages({
      'string.min': 'El nombre del contacto de emergencia debe tener al menos 2 caracteres',
      'string.max': 'El nombre del contacto de emergencia no puede tener más de 200 caracteres',
      'string.pattern.base': 'El nombre del contacto de emergencia solo puede contener letras y espacios'
    }),

  emergencyContactPhone: Joi.string()
    .pattern(/^[\d\-\+\(\)\s]+$/)
    .min(10)
    .max(20)
    .messages({
      'string.pattern.base': 'El teléfono de emergencia solo puede contener números, espacios y símbolos (+, -, (), )',
      'string.min': 'El teléfono de emergencia debe tener al menos 10 caracteres',
      'string.max': 'El teléfono de emergencia no puede tener más de 20 caracteres'
    }),

  emergencyContactRelation: Joi.string()
    .max(50)
    .messages({
      'string.max': 'La relación del contacto de emergencia no puede tener más de 50 caracteres'
    }),

  insurance: Joi.string()
    .max(100)
    .allow('')
    .messages({
      'string.max': 'El seguro no puede tener más de 100 caracteres'
    }),

  insuranceNumber: Joi.string()
    .max(50)
    .allow('')
    .messages({
      'string.max': 'El número de seguro no puede tener más de 50 caracteres'
    }),

  referredBy: Joi.string()
    .max(200)
    .allow('')
    .messages({
      'string.max': 'Referido por no puede tener más de 200 caracteres'
    }),

  notes: Joi.string()
    .max(2000)
    .allow('')
    .messages({
      'string.max': 'Las notas no pueden tener más de 2000 caracteres'
    }),

  isActive: Joi.boolean()
    .default(true)
});

// Validación para actualizar paciente
const updatePatientSchema = Joi.object({
  firstName: Joi.string()
    .min(2)
    .max(100)
    .pattern(/^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$/)
    .messages({
      'string.min': 'El nombre debe tener al menos 2 caracteres',
      'string.max': 'El nombre no puede tener más de 100 caracteres',
      'string.pattern.base': 'El nombre solo puede contener letras y espacios'
    }),

  lastName: Joi.string()
    .min(2)
    .max(100)
    .pattern(/^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$/)
    .messages({
      'string.min': 'El apellido debe tener al menos 2 caracteres',
      'string.max': 'El apellido no puede tener más de 100 caracteres',
      'string.pattern.base': 'El apellido solo puede contener letras y espacios'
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

  bloodType: Joi.string()
    .valid('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-')
    .allow(null)
    .messages({
      'any.only': 'El tipo de sangre debe ser: A+, A-, B+, B-, AB+, AB-, O+, O-'
    }),

  allergies: Joi.string()
    .max(1000)
    .allow('')
    .allow(null)
    .messages({
      'string.max': 'Las alergias no pueden tener más de 1000 caracteres'
    }),

  chronicDiseases: Joi.string()
    .max(1000)
    .allow('')
    .allow(null)
    .messages({
      'string.max': 'Las enfermedades crónicas no pueden tener más de 1000 caracteres'
    }),

  currentMedications: Joi.string()
    .max(1000)
    .allow('')
    .allow(null)
    .messages({
      'string.max': 'Los medicamentos actuales no pueden tener más de 1000 caracteres'
    }),

  emergencyContactName: Joi.string()
    .min(2)
    .max(200)
    .pattern(/^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$/)
    .allow('')
    .allow(null)
    .messages({
      'string.min': 'El nombre del contacto de emergencia debe tener al menos 2 caracteres',
      'string.max': 'El nombre del contacto de emergencia no puede tener más de 200 caracteres',
      'string.pattern.base': 'El nombre del contacto de emergencia solo puede contener letras y espacios'
    }),

  emergencyContactPhone: Joi.string()
    .pattern(/^[\d\-\+\(\)\s]+$/)
    .min(10)
    .max(20)
    .allow('')
    .allow(null)
    .messages({
      'string.pattern.base': 'El teléfono de emergencia solo puede contener números, espacios y símbolos (+, -, (), )',
      'string.min': 'El teléfono de emergencia debe tener al menos 10 caracteres',
      'string.max': 'El teléfono de emergencia no puede tener más de 20 caracteres'
    }),

  emergencyContactRelation: Joi.string()
    .max(50)
    .allow('')
    .allow(null)
    .messages({
      'string.max': 'La relación del contacto de emergencia no puede tener más de 50 caracteres'
    }),

  insurance: Joi.string()
    .max(100)
    .allow('')
    .allow(null)
    .messages({
      'string.max': 'El seguro no puede tener más de 100 caracteres'
    }),

  insuranceNumber: Joi.string()
    .max(50)
    .allow('')
    .allow(null)
    .messages({
      'string.max': 'El número de seguro no puede tener más de 50 caracteres'
    }),

  referredBy: Joi.string()
    .max(200)
    .allow('')
    .allow(null)
    .messages({
      'string.max': 'Referido por no puede tener más de 200 caracteres'
    }),

  notes: Joi.string()
    .max(2000)
    .allow('')
    .allow(null)
    .messages({
      'string.max': 'Las notas no pueden tener más de 2000 caracteres'
    }),

  isActive: Joi.boolean()
});

module.exports = {
  createPatientSchema,
  updatePatientSchema
};