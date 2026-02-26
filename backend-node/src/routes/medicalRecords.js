const Router = require('koa-router');
const { MedicalRecord, Patient, User } = require('../models');

const router = new Router({ prefix: '/api/medical-records' });

// Obtener todos los registros médicos
router.get('/', async (ctx) => {
  const records = await MedicalRecord.findAll({
    include: [
      { association: 'patient' },
      { association: 'doctor', attributes: ['id', 'firstName', 'lastName'] }
    ],
    order: [['date', 'DESC']]
  });

  ctx.body = { medicalRecords: records };
});

// Crear registro médico
router.post('/', async (ctx) => {
  try {
    const record = await MedicalRecord.create({
      ...ctx.request.body,
      doctorId: ctx.state.user.userId,
      createdById: ctx.state.user.userId
    });

    const createdRecord = await MedicalRecord.findByPk(record.id, {
      include: [
        { association: 'patient' },
        { association: 'doctor', attributes: ['id', 'firstName', 'lastName'] }
      ]
    });

    ctx.status = 201;
    ctx.body = { message: 'Registro médico creado exitosamente', medicalRecord: createdRecord };
  } catch (error) {
    throw error;
  }
});

module.exports = router;