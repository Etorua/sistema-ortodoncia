const Router = require('koa-router');
const { Appointment, Patient, User } = require('../models');

const router = new Router({ prefix: '/api/appointments' });

// Obtener todas las citas
router.get('/', async (ctx) => {
  const appointments = await Appointment.findAll({
    include: [
      {
        association: 'patient',
        include: [{ association: 'user', attributes: ['firstName', 'lastName'] }]
      },
      {
        association: 'doctor',
        attributes: ['id', 'firstName', 'lastName']
      }
    ],
    order: [['appointmentDate', 'ASC'], ['appointmentTime', 'ASC']]
  });

  ctx.body = { appointments };
});

// Crear cita
router.post('/', async (ctx) => {
  try {
    const appointment = await Appointment.create({
      ...ctx.request.body,
      createdById: ctx.state.user.userId
    });

    const createdAppointment = await Appointment.findByPk(appointment.id, {
      include: [
        {
          association: 'patient',
          include: [{ association: 'user', attributes: ['firstName', 'lastName'] }]
        },
        {
          association: 'doctor',
          attributes: ['id', 'firstName', 'lastName']
        }
      ]
    });

    ctx.status = 201;
    ctx.body = { message: 'Cita creada exitosamente', appointment: createdAppointment };
  } catch (error) {
    throw error;
  }
});

// Otras rutas básicas...
router.get('/:id', async (ctx) => {
  const appointment = await Appointment.findByPk(ctx.params.id, {
    include: [
      { association: 'patient' },
      { association: 'doctor', attributes: ['id', 'firstName', 'lastName'] }
    ]
  });

  if (!appointment) {
    ctx.status = 404;
    ctx.body = { error: 'Not Found', message: 'Cita no encontrada' };
    return;
  }

  ctx.body = { appointment };
});

module.exports = router;