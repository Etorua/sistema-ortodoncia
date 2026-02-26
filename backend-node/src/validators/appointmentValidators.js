const Joi = require('joi');

/**
 * Esquemas de validación para citas médicas
 */

// Validación para crear cita
const createAppointmentSchema = Joi.object({
  patientId: Joi.string()
    .uuid()
    .required()
    .messages({
      'string.guid': 'El ID del paciente debe ser un UUID válido',
      'any.required': 'El ID del paciente es requerido'
    }),

  doctorId: Joi.string()
    .uuid()
    .required()
    .messages({
      'string.guid': 'El ID del doctor debe ser un UUID válido',
      'any.required': 'El ID del doctor es requerido'
    }),

  appointmentDate: Joi.date()
    .min('now')
    .required()
    .messages({
      'date.min': 'La fecha de la cita no puede ser en el pasado',
      'any.required': 'La fecha de la cita es requerida'
    }),

  appointmentTime: Joi.string()
    .pattern(/^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$/)
    .required()
    .messages({
      'string.pattern.base': 'La hora debe estar en formato HH:mm (ej: 14:30)',
      'any.required': 'La hora de la cita es requerida'
    }),

  endTime: Joi.string()
    .pattern(/^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$/)
    .messages({
      'string.pattern.base': 'La hora de fin debe estar en formato HH:mm (ej: 15:30)'
    }),

  type: Joi.string()
    .valid('consultation', 'cleaning', 'extraction', 'filling', 'root_canal', 'orthodontics', 'surgery', 'emergency', 'follow_up')
    .default('consultation')
    .messages({
      'any.only': 'El tipo de cita debe ser uno de: consultation, cleaning, extraction, filling, root_canal, orthodontics, surgery, emergency, follow_up'
    }),

  priority: Joi.string()
    .valid('low', 'normal', 'high', 'urgent')
    .default('normal')
    .messages({
      'any.only': 'La prioridad debe ser: low, normal, high o urgent'
    }),

  reason: Joi.string()
    .max(500)
    .messages({
      'string.max': 'El motivo no puede tener más de 500 caracteres'
    }),

  notes: Joi.string()
    .max(1000)
    .allow('')
    .messages({
      'string.max': 'Las notas no pueden tener más de 1000 caracteres'
    }),

  symptoms: Joi.string()
    .max(1000)
    .allow('')
    .messages({
      'string.max': 'Los síntomas no pueden tener más de 1000 caracteres'
    }),

  cost: Joi.number()
    .precision(2)
    .min(0)
    .max(999999.99)
    .messages({
      'number.min': 'El costo no puede ser negativo',
      'number.max': 'El costo no puede ser mayor a 999,999.99',
      'number.precision': 'El costo debe tener máximo 2 decimales'
    }),

  reminderSent: Joi.boolean()
    .default(false)
});

// Validación para actualizar cita
const updateAppointmentSchema = Joi.object({
  appointmentDate: Joi.date()
    .min('now')
    .messages({
      'date.min': 'La fecha de la cita no puede ser en el pasado'
    }),

  appointmentTime: Joi.string()
    .pattern(/^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$/)
    .messages({
      'string.pattern.base': 'La hora debe estar en formato HH:mm (ej: 14:30)'
    }),

  endTime: Joi.string()
    .pattern(/^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$/)
    .messages({
      'string.pattern.base': 'La hora de fin debe estar en formato HH:mm (ej: 15:30)'
    }),

  type: Joi.string()
    .valid('consultation', 'cleaning', 'extraction', 'filling', 'root_canal', 'orthodontics', 'surgery', 'emergency', 'follow_up')
    .messages({
      'any.only': 'El tipo de cita debe ser uno de: consultation, cleaning, extraction, filling, root_canal, orthodontics, surgery, emergency, follow_up'
    }),

  status: Joi.string()
    .valid('scheduled', 'confirmed', 'in_progress', 'completed', 'cancelled', 'no_show')
    .messages({
      'any.only': 'El estado debe ser: scheduled, confirmed, in_progress, completed, cancelled o no_show'
    }),

  priority: Joi.string()
    .valid('low', 'normal', 'high', 'urgent')
    .messages({
      'any.only': 'La prioridad debe ser: low, normal, high o urgent'
    }),

  reason: Joi.string()
    .max(500)
    .allow('')
    .messages({
      'string.max': 'El motivo no puede tener más de 500 caracteres'
    }),

  notes: Joi.string()
    .max(1000)
    .allow('')
    .messages({
      'string.max': 'Las notas no pueden tener más de 1000 caracteres'
    }),

  symptoms: Joi.string()
    .max(1000)
    .allow('')
    .messages({
      'string.max': 'Los síntomas no pueden tener más de 1000 caracteres'
    }),

  diagnosis: Joi.string()
    .max(1000)
    .allow('')
    .messages({
      'string.max': 'El diagnóstico no puede tener más de 1000 caracteres'
    }),

  treatment: Joi.string()
    .max(1000)
    .allow('')
    .messages({
      'string.max': 'El tratamiento no puede tener más de 1000 caracteres'
    }),

  prescriptions: Joi.string()
    .max(1000)
    .allow('')
    .messages({
      'string.max': 'Las prescripciones no pueden tener más de 1000 caracteres'
    }),

  cost: Joi.number()
    .precision(2)
    .min(0)
    .max(999999.99)
    .messages({
      'number.min': 'El costo no puede ser negativo',
      'number.max': 'El costo no puede ser mayor a 999,999.99',
      'number.precision': 'El costo debe tener máximo 2 decimales'
    }),

  paid: Joi.number()
    .precision(2)
    .min(0)
    .max(999999.99)
    .messages({
      'number.min': 'El monto pagado no puede ser negativo',
      'number.max': 'El monto pagado no puede ser mayor a 999,999.99',
      'number.precision': 'El monto pagado debe tener máximo 2 decimales'
    }),

  paymentStatus: Joi.string()
    .valid('pending', 'partial', 'paid')
    .messages({
      'any.only': 'El estado de pago debe ser: pending, partial o paid'
    }),

  paymentMethod: Joi.string()
    .valid('cash', 'card', 'transfer', 'check')
    .messages({
      'any.only': 'El método de pago debe ser: cash, card, transfer o check'
    }),

  followUpDate: Joi.date()
    .min('now')
    .messages({
      'date.min': 'La fecha de seguimiento no puede ser en el pasado'
    }),

  followUpNotes: Joi.string()
    .max(1000)
    .allow('')
    .messages({
      'string.max': 'Las notas de seguimiento no pueden tener más de 1000 caracteres'
    }),

  cancellationReason: Joi.string()
    .max(500)
    .allow('')
    .messages({
      'string.max': 'La razón de cancelación no puede tener más de 500 caracteres'
    })
});

// Validación para búsqueda de citas
const searchAppointmentsSchema = Joi.object({
  patientId: Joi.string()
    .uuid()
    .messages({
      'string.guid': 'El ID del paciente debe ser un UUID válido'
    }),

  doctorId: Joi.string()
    .uuid()
    .messages({
      'string.guid': 'El ID del doctor debe ser un UUID válido'
    }),

  startDate: Joi.date()
    .messages({
      'date.base': 'La fecha de inicio debe ser una fecha válida'
    }),

  endDate: Joi.date()
    .min(Joi.ref('startDate'))
    .messages({
      'date.base': 'La fecha de fin debe ser una fecha válida',
      'date.min': 'La fecha de fin debe ser posterior a la fecha de inicio'
    }),

  status: Joi.string()
    .valid('scheduled', 'confirmed', 'in_progress', 'completed', 'cancelled', 'no_show')
    .messages({
      'any.only': 'El estado debe ser: scheduled, confirmed, in_progress, completed, cancelled o no_show'
    }),

  type: Joi.string()
    .valid('consultation', 'cleaning', 'extraction', 'filling', 'root_canal', 'orthodontics', 'surgery', 'emergency', 'follow_up')
    .messages({
      'any.only': 'El tipo de cita debe ser uno de: consultation, cleaning, extraction, filling, root_canal, orthodontics, surgery, emergency, follow_up'
    }),

  priority: Joi.string()
    .valid('low', 'normal', 'high', 'urgent')
    .messages({
      'any.only': 'La prioridad debe ser: low, normal, high o urgent'
    })
});

module.exports = {
  createAppointmentSchema,
  updateAppointmentSchema,
  searchAppointmentsSchema
};