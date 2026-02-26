const Router = require('koa-router');
const { Periodontogram, Patient, User } = require('../models');

const router = new Router({ prefix: '/api/periodontograms' });

// Obtener todos los periodontogramas
router.get('/', async (ctx) => {
  const periodontograms = await Periodontogram.findAll({
    include: [
      { association: 'patient' },
      { association: 'doctor', attributes: ['id', 'firstName', 'lastName'] }
    ],
    order: [['date', 'DESC']]
  });

  ctx.body = { periodontograms };
});

// Crear periodontograma
router.post('/', async (ctx) => {
  try {
    const periodontogram = await Periodontogram.create({
      ...ctx.request.body,
      doctorId: ctx.state.user.userId,
      createdById: ctx.state.user.userId
    });

    const createdPeriodontogram = await Periodontogram.findByPk(periodontogram.id, {
      include: [
        { association: 'patient' },
        { association: 'doctor', attributes: ['id', 'firstName', 'lastName'] }
      ]
    });

    ctx.status = 201;
    ctx.body = { message: 'Periodontograma creado exitosamente', periodontogram: createdPeriodontogram };
  } catch (error) {
    throw error;
  }
});

module.exports = router;