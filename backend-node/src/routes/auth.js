const Router = require('koa-router');
const AuthController = require('../controllers/AuthController');
const { validate, validateParams, commonSchemas } = require('../middlewares/validation');
const { 
  registerSchema, 
  loginSchema, 
  changePasswordSchema, 
  updateProfileSchema 
} = require('../validators/authValidators');

const router = new Router({ prefix: '/api/auth' });

// Registro de usuario
router.post('/register', validate(registerSchema), AuthController.register);

// Login de usuario
router.post('/login', validate(loginSchema), AuthController.login);

// Obtener información del usuario actual (requiere autenticación)
router.get('/me', AuthController.me);

// Actualizar perfil del usuario (requiere autenticación)
router.put('/profile', validate(updateProfileSchema), AuthController.updateProfile);

// Cambiar contraseña (requiere autenticación)
router.put('/change-password', validate(changePasswordSchema), AuthController.changePassword);

// Logout (requiere autenticación)
router.post('/logout', AuthController.logout);

module.exports = router;