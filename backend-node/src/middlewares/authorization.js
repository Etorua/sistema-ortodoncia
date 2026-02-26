/**
 * Middleware de autorización avanzado
 * Sistema granular de permisos por roles y recursos
 */

/**
 * Definición de recursos y permisos
 */
const RESOURCES = {
  USERS: 'users',
  PATIENTS: 'patients', 
  APPOINTMENTS: 'appointments',
  MEDICAL_RECORDS: 'medical_records',
  PERIODONTOGRAMS: 'periodontograms',
  REPORTS: 'reports',
  SETTINGS: 'settings'
};

const ACTIONS = {
  CREATE: 'create',
  READ: 'read',
  UPDATE: 'update',
  DELETE: 'delete',
  LIST: 'list',
  EXPORT: 'export'
};

const ROLES = {
  ADMIN: 'admin',
  DOCTOR: 'doctor',
  RECEPTIONIST: 'receptionist',
  PATIENT: 'patient'
};

/**
 * Matriz de permisos por rol
 */
const PERMISSIONS = {
  [ROLES.ADMIN]: {
    [RESOURCES.USERS]: [ACTIONS.CREATE, ACTIONS.READ, ACTIONS.UPDATE, ACTIONS.DELETE, ACTIONS.LIST],
    [RESOURCES.PATIENTS]: [ACTIONS.CREATE, ACTIONS.READ, ACTIONS.UPDATE, ACTIONS.DELETE, ACTIONS.LIST, ACTIONS.EXPORT],
    [RESOURCES.APPOINTMENTS]: [ACTIONS.CREATE, ACTIONS.READ, ACTIONS.UPDATE, ACTIONS.DELETE, ACTIONS.LIST, ACTIONS.EXPORT],
    [RESOURCES.MEDICAL_RECORDS]: [ACTIONS.CREATE, ACTIONS.READ, ACTIONS.UPDATE, ACTIONS.DELETE, ACTIONS.LIST, ACTIONS.EXPORT],
    [RESOURCES.PERIODONTOGRAMS]: [ACTIONS.CREATE, ACTIONS.READ, ACTIONS.UPDATE, ACTIONS.DELETE, ACTIONS.LIST, ACTIONS.EXPORT],
    [RESOURCES.REPORTS]: [ACTIONS.CREATE, ACTIONS.READ, ACTIONS.UPDATE, ACTIONS.DELETE, ACTIONS.LIST, ACTIONS.EXPORT],
    [RESOURCES.SETTINGS]: [ACTIONS.CREATE, ACTIONS.READ, ACTIONS.UPDATE, ACTIONS.DELETE, ACTIONS.LIST]
  },

  [ROLES.DOCTOR]: {
    [RESOURCES.USERS]: [ACTIONS.READ], // Solo puede ver su propio perfil
    [RESOURCES.PATIENTS]: [ACTIONS.CREATE, ACTIONS.READ, ACTIONS.UPDATE, ACTIONS.LIST],
    [RESOURCES.APPOINTMENTS]: [ACTIONS.CREATE, ACTIONS.READ, ACTIONS.UPDATE, ACTIONS.LIST],
    [RESOURCES.MEDICAL_RECORDS]: [ACTIONS.CREATE, ACTIONS.READ, ACTIONS.UPDATE, ACTIONS.LIST],
    [RESOURCES.PERIODONTOGRAMS]: [ACTIONS.CREATE, ACTIONS.READ, ACTIONS.UPDATE, ACTIONS.LIST],
    [RESOURCES.REPORTS]: [ACTIONS.READ, ACTIONS.LIST, ACTIONS.EXPORT]
  },

  [ROLES.RECEPTIONIST]: {
    [RESOURCES.USERS]: [ACTIONS.READ], // Solo puede ver su propio perfil
    [RESOURCES.PATIENTS]: [ACTIONS.CREATE, ACTIONS.READ, ACTIONS.UPDATE, ACTIONS.LIST],
    [RESOURCES.APPOINTMENTS]: [ACTIONS.CREATE, ACTIONS.READ, ACTIONS.UPDATE, ACTIONS.LIST],
    [RESOURCES.MEDICAL_RECORDS]: [ACTIONS.READ, ACTIONS.LIST],
    [RESOURCES.PERIODONTOGRAMS]: [ACTIONS.READ, ACTIONS.LIST],
    [RESOURCES.REPORTS]: [ACTIONS.READ, ACTIONS.LIST]
  },

  [ROLES.PATIENT]: {
    [RESOURCES.USERS]: [ACTIONS.READ, ACTIONS.UPDATE], // Solo su propio perfil
    [RESOURCES.PATIENTS]: [ACTIONS.READ, ACTIONS.UPDATE], // Solo sus propios datos
    [RESOURCES.APPOINTMENTS]: [ACTIONS.READ, ACTIONS.LIST], // Solo sus propias citas
    [RESOURCES.MEDICAL_RECORDS]: [ACTIONS.READ, ACTIONS.LIST], // Solo sus propios registros
    [RESOURCES.PERIODONTOGRAMS]: [ACTIONS.READ, ACTIONS.LIST] // Solo sus propios periodontogramas
  }
};

/**
 * Verificar si un rol tiene permiso para realizar una acción en un recurso
 */
function hasPermission(role, resource, action) {
  const rolePermissions = PERMISSIONS[role];
  if (!rolePermissions) return false;

  const resourcePermissions = rolePermissions[resource];
  if (!resourcePermissions) return false;

  return resourcePermissions.includes(action);
}

/**
 * Middleware principal de autorización
 */
function authorize(resource, action, options = {}) {
  return async (ctx, next) => {
    try {
      const user = ctx.state.user;
      
      if (!user) {
        ctx.status = 401;
        ctx.body = {
          error: 'Unauthorized',
          message: 'Token de autenticación requerido'
        };
        return;
      }

      const userRole = user.role;
      const userId = user.userId;

      // Verificar permiso básico por rol
      if (!hasPermission(userRole, resource, action)) {
        ctx.status = 403;
        ctx.body = {
          error: 'Forbidden',
          message: `No tienes permisos para ${action} en ${resource}`
        };
        return;
      }

      // Verificaciones adicionales para recursos específicos
      if (options.ownershipCheck) {
        const isOwner = await checkOwnership(ctx, userId, userRole, resource, options);
        if (!isOwner) {
          ctx.status = 403;
          ctx.body = {
            error: 'Forbidden',
            message: 'No tienes permisos para acceder a este recurso'
          };
          return;
        }
      }

      // Agregar información de permisos al contexto
      ctx.state.permissions = {
        role: userRole,
        resource,
        action,
        userId
      };

      await next();
    } catch (error) {
      console.error('Error en middleware de autorización:', error);
      ctx.status = 500;
      ctx.body = {
        error: 'Internal Server Error',
        message: 'Error interno en la verificación de permisos'
      };
    }
  };
}

/**
 * Verificar propiedad del recurso (para pacientes)
 */
async function checkOwnership(ctx, userId, userRole, resource, options) {
  if (userRole === ROLES.ADMIN || userRole === ROLES.DOCTOR) {
    return true; // Admin y doctores tienen acceso completo
  }

  if (userRole === ROLES.PATIENT) {
    const resourceId = ctx.params.id || options.resourceId;
    
    switch (resource) {
      case RESOURCES.USERS:
        // Los pacientes solo pueden acceder a su propio perfil
        return resourceId === userId;

      case RESOURCES.PATIENTS:
        // Verificar que el paciente solo acceda a sus propios datos
        const { Patient } = require('../models');
        const patient = await Patient.findOne({ where: { userId, id: resourceId } });
        return !!patient;

      case RESOURCES.APPOINTMENTS:
      case RESOURCES.MEDICAL_RECORDS:
      case RESOURCES.PERIODONTOGRAMS:
        // Verificar que el recurso pertenezca al paciente
        return await checkResourceOwnership(resource, resourceId, userId);

      default:
        return false;
    }
  }

  if (userRole === ROLES.RECEPTIONIST) {
    // Las recepcionistas tienen acceso limitado pero no de propiedad
    return true;
  }

  return false;
}

/**
 * Verificar propiedad específica de recursos médicos
 */
async function checkResourceOwnership(resource, resourceId, userId) {
  const { Patient, Appointment, MedicalRecord, Periodontogram } = require('../models');
  
  try {
    // Obtener el perfil del paciente del usuario
    const patient = await Patient.findOne({ where: { userId } });
    if (!patient) return false;

    const patientId = patient.id;

    switch (resource) {
      case RESOURCES.APPOINTMENTS:
        const appointment = await Appointment.findOne({ 
          where: { id: resourceId, patientId } 
        });
        return !!appointment;

      case RESOURCES.MEDICAL_RECORDS:
        const medicalRecord = await MedicalRecord.findOne({ 
          where: { id: resourceId, patientId } 
        });
        return !!medicalRecord;

      case RESOURCES.PERIODONTOGRAMS:
        const periodontogram = await Periodontogram.findOne({ 
          where: { id: resourceId, patientId } 
        });
        return !!periodontogram;

      default:
        return false;
    }
  } catch (error) {
    console.error('Error verificando propiedad del recurso:', error);
    return false;
  }
}

/**
 * Middlewares específicos para recursos comunes
 */
const requireAdmin = () => authorize(RESOURCES.SETTINGS, ACTIONS.READ);

const requireDoctor = () => authorize(RESOURCES.MEDICAL_RECORDS, ACTIONS.CREATE);

const requireDoctorOrAdmin = () => async (ctx, next) => {
  const userRole = ctx.state.user?.role;
  if (userRole === ROLES.ADMIN || userRole === ROLES.DOCTOR) {
    await next();
  } else {
    ctx.status = 403;
    ctx.body = {
      error: 'Forbidden',
      message: 'Se requieren permisos de doctor o administrador'
    };
  }
};

/**
 * Middleware para verificar múltiples permisos
 */
function requireAnyOf(permissions) {
  return async (ctx, next) => {
    const userRole = ctx.state.user?.role;
    
    const hasAnyPermission = permissions.some(({ resource, action }) => 
      hasPermission(userRole, resource, action)
    );

    if (hasAnyPermission) {
      await next();
    } else {
      ctx.status = 403;
      ctx.body = {
        error: 'Forbidden',
        message: 'No tienes los permisos necesarios para esta acción'
      };
    }
  };
}

/**
 * Middleware para aplicar filtros basados en rol
 */
function applyRoleFilters() {
  return async (ctx, next) => {
    const userRole = ctx.state.user?.role;
    const userId = ctx.state.user?.userId;

    // Para pacientes, filtrar solo sus propios datos
    if (userRole === ROLES.PATIENT) {
      const { Patient } = require('../models');
      const patient = await Patient.findOne({ where: { userId } });
      
      if (patient) {
        ctx.state.patientFilter = { patientId: patient.id };
      }
    }

    await next();
  };
}

module.exports = {
  authorize,
  requireAdmin,
  requireDoctor,
  requireDoctorOrAdmin,
  requireAnyOf,
  applyRoleFilters,
  hasPermission,
  RESOURCES,
  ACTIONS,
  ROLES
};