const Router = require('koa-router');
const { Patient, User } = require('../models');
const { validate, validateParams, validateQuery, commonSchemas } = require('../middlewares/validation');
const { authorize, applyRoleFilters, RESOURCES, ACTIONS } = require('../middlewares/authorization');
const { createPatientSchema, updatePatientSchema } = require('../validators/patientValidators');

const router = new Router({ prefix: '/api/patients' });

// Obtener todos los pacientes
router.get('/', 
  authorize(RESOURCES.PATIENTS, ACTIONS.LIST),
  validateQuery(commonSchemas.paginationQuery),
  applyRoleFilters(),
  async (ctx) => {
    const { page, limit, search, sortBy = 'createdAt', sortOrder = 'desc' } = ctx.query;
    const offset = (page - 1) * limit;

    // Construir filtros de búsqueda
    let whereClause = {};
    if (search) {
      whereClause = {
        $or: [
          { firstName: { $iLike: `%${search}%` } },
          { lastName: { $iLike: `%${search}%` } },
          { patientCode: { $iLike: `%${search}%` } }
        ]
      };
    }

    // Aplicar filtros de rol si existen
    if (ctx.state.patientFilter) {
      whereClause = { ...whereClause, ...ctx.state.patientFilter };
    }

    const { count, rows: patients } = await Patient.findAndCountAll({
      where: whereClause,
      include: [
        {
          association: 'user',
          attributes: { exclude: ['password'] }
        }
      ],
      order: [[sortBy, sortOrder.toUpperCase()]],
      limit,
      offset
    });

    ctx.body = { 
      patients,
      pagination: {
        total: count,
        page,
        limit,
        totalPages: Math.ceil(count / limit)
      }
    };
  }
);

// Obtener paciente por ID
router.get('/:id', 
  validateParams(commonSchemas.uuidParam),
  authorize(RESOURCES.PATIENTS, ACTIONS.READ, { ownershipCheck: true }),
  async (ctx) => {
    const patient = await Patient.findByPk(ctx.params.id, {
      include: [
        {
          association: 'user',
          attributes: { exclude: ['password'] }
        },
        {
          association: 'appointments',
          include: [
            { association: 'doctor', attributes: ['id', 'firstName', 'lastName'] }
          ]
        },
        {
          association: 'medicalRecords',
          include: [
            { association: 'doctor', attributes: ['id', 'firstName', 'lastName'] }
          ]
        },
        {
          association: 'periodontograms',
          include: [
            { association: 'doctor', attributes: ['id', 'firstName', 'lastName'] }
          ]
        }
      ]
    });

    if (!patient) {
      ctx.status = 404;
      ctx.body = { error: 'Not Found', message: 'Paciente no encontrado' };
      return;
    }

    ctx.body = { patient };
  }
);

// Crear paciente
router.post('/', 
  authorize(RESOURCES.PATIENTS, ACTIONS.CREATE),
  validate(createPatientSchema),
  async (ctx) => {
    try {
      const patientData = ctx.request.body;
      
      // Si se proporciona un userId, verificar que el usuario existe
      if (patientData.userId) {
        const user = await User.findByPk(patientData.userId);
        if (!user) {
          ctx.status = 400;
          ctx.body = { error: 'Bad Request', message: 'Usuario no encontrado' };
          return;
        }
      }

      const patient = await Patient.create(patientData);
      
      const createdPatient = await Patient.findByPk(patient.id, {
        include: [
          {
            association: 'user',
            attributes: { exclude: ['password'] }
          }
        ]
      });

      ctx.status = 201;
      ctx.body = { message: 'Paciente creado exitosamente', patient: createdPatient };
    } catch (error) {
      throw error;
    }
  }
);

// Actualizar paciente
router.put('/:id', 
  validateParams(commonSchemas.uuidParam),
  authorize(RESOURCES.PATIENTS, ACTIONS.UPDATE, { ownershipCheck: true }),
  validate(updatePatientSchema),
  async (ctx) => {
    const patient = await Patient.findByPk(ctx.params.id);
    
    if (!patient) {
      ctx.status = 404;
      ctx.body = { error: 'Not Found', message: 'Paciente no encontrado' };
      return;
    }

    await patient.update(ctx.request.body);
    
    const updatedPatient = await Patient.findByPk(patient.id, {
      include: [
        {
          association: 'user',
          attributes: { exclude: ['password'] }
        }
      ]
    });

    ctx.body = { message: 'Paciente actualizado exitosamente', patient: updatedPatient };
  }
);

// Eliminar paciente
router.delete('/:id', 
  validateParams(commonSchemas.uuidParam),
  authorize(RESOURCES.PATIENTS, ACTIONS.DELETE),
  async (ctx) => {
    const patient = await Patient.findByPk(ctx.params.id);
    
    if (!patient) {
      ctx.status = 404;
      ctx.body = { error: 'Not Found', message: 'Paciente no encontrado' };
      return;
    }

    await patient.destroy();
    ctx.body = { message: 'Paciente eliminado exitosamente' };
  }
);

// Buscar pacientes
router.get('/search/:query', 
  authorize(RESOURCES.PATIENTS, ACTIONS.LIST),
  async (ctx) => {
    const { query } = ctx.params;
    
    const patients = await Patient.findAll({
      where: {
        $or: [
          { firstName: { $iLike: `%${query}%` } },
          { lastName: { $iLike: `%${query}%` } },
          { patientCode: { $iLike: `%${query}%` } }
        ]
      },
      include: [
        {
          association: 'user',
          attributes: { exclude: ['password'] }
        }
      ],
      limit: 10
    });

    ctx.body = { patients };
  }
);

module.exports = router;