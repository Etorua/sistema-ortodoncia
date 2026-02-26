const Router = require('koa-router');
const { User } = require('../models');

const router = new Router({ prefix: '/api/users' });

// Obtener todos los usuarios (solo admin)
router.get('/', async (ctx) => {
  // Verificar permisos de admin
  if (ctx.state.user.role !== 'admin') {
    ctx.status = 403;
    ctx.body = { error: 'Forbidden', message: 'Solo administradores pueden ver todos los usuarios' };
    return;
  }

  const users = await User.findAll({
    include: [
      {
        association: 'patientProfile',
        required: false
      }
    ]
  });

  ctx.body = { users };
});

// Obtener usuario por ID
router.get('/:id', async (ctx) => {
  const { id } = ctx.params;
  const currentUserId = ctx.state.user.userId;
  const currentUserRole = ctx.state.user.role;

  // Solo el propio usuario, doctores o admins pueden ver el perfil
  if (id !== currentUserId && !['admin', 'doctor'].includes(currentUserRole)) {
    ctx.status = 403;
    ctx.body = { error: 'Forbidden', message: 'No tienes permisos para ver este usuario' };
    return;
  }

  const user = await User.findByPk(id, {
    include: [
      {
        association: 'patientProfile',
        required: false
      }
    ]
  });

  if (!user) {
    ctx.status = 404;
    ctx.body = { error: 'Not Found', message: 'Usuario no encontrado' };
    return;
  }

  ctx.body = { user };
});

// Crear usuario (solo admin)
router.post('/', async (ctx) => {
  if (ctx.state.user.role !== 'admin') {
    ctx.status = 403;
    ctx.body = { error: 'Forbidden', message: 'Solo administradores pueden crear usuarios' };
    return;
  }

  try {
    const user = await User.create(ctx.request.body);
    ctx.status = 201;
    ctx.body = { message: 'Usuario creado exitosamente', user };
  } catch (error) {
    throw error;
  }
});

// Actualizar usuario
router.put('/:id', async (ctx) => {
  const { id } = ctx.params;
  const currentUserId = ctx.state.user.userId;
  const currentUserRole = ctx.state.user.role;

  // Solo el propio usuario o admin pueden actualizar
  if (id !== currentUserId && currentUserRole !== 'admin') {
    ctx.status = 403;
    ctx.body = { error: 'Forbidden', message: 'No tienes permisos para actualizar este usuario' };
    return;
  }

  const user = await User.findByPk(id);
  if (!user) {
    ctx.status = 404;
    ctx.body = { error: 'Not Found', message: 'Usuario no encontrado' };
    return;
  }

  const updateData = { ...ctx.request.body };
  
  // Los usuarios no admin no pueden cambiar el rol
  if (currentUserRole !== 'admin') {
    delete updateData.role;
  }

  await user.update(updateData);
  ctx.body = { message: 'Usuario actualizado exitosamente', user };
});

// Eliminar usuario (solo admin)
router.delete('/:id', async (ctx) => {
  if (ctx.state.user.role !== 'admin') {
    ctx.status = 403;
    ctx.body = { error: 'Forbidden', message: 'Solo administradores pueden eliminar usuarios' };
    return;
  }

  const user = await User.findByPk(ctx.params.id);
  if (!user) {
    ctx.status = 404;
    ctx.body = { error: 'Not Found', message: 'Usuario no encontrado' };
    return;
  }

  await user.destroy();
  ctx.body = { message: 'Usuario eliminado exitosamente' };
});

module.exports = router;