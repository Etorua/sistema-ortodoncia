const jwt = require('jsonwebtoken');
const { User } = require('../models');
const { ValidationError } = require('sequelize');
const { 
  logger, 
  logAuth, 
  logSecurity, 
  logOperation,
  logValidationError 
} = require('../utils/logger');

class AuthController {
  // Registro de usuario
  static async register(ctx) {
    try {
      const { username, email, password, firstName, lastName, role = 'patient' } = ctx.request.body;

      // Validar datos requeridos
      if (!username || !email || !password) {
        logValidationError(
          ['Username, email y password son requeridos'],
          null,
          '/api/auth/register'
        );
        
        ctx.status = 400;
        ctx.body = {
          error: 'Validation Error',
          message: 'Username, email y password son requeridos'
        };
        return;
      }

      // Verificar si el usuario ya existe
      const existingUser = await User.findOne({
        where: {
          $or: [
            { username },
            { email }
          ]
        }
      });

      if (existingUser) {
        logSecurity('Intento de registro con usuario existente', {
          username,
          email,
          ip: ctx.ip,
          userAgent: ctx.get('User-Agent')
        });
        
        ctx.status = 409;
        ctx.body = {
          error: 'Conflict',
          message: 'El usuario o email ya existe'
        };
        return;
      }

      // Crear usuario
      const user = await User.create({
        username,
        email,
        password,
        firstName,
        lastName,
        role
      });

      // Log de registro exitoso
      logAuth('user_registered', user.id, {
        username: user.username,
        email: user.email,
        role: user.role,
        ip: ctx.ip,
        userAgent: ctx.get('User-Agent')
      });

      logOperation('CREATE', 'User', user.id, user.id, {
        username: user.username,
        email: user.email,
        role: user.role
      });

      // Generar token
      const token = jwt.sign(
        { 
          userId: user.id, 
          username: user.username, 
          role: user.role 
        },
        process.env.JWT_SECRET,
        { expiresIn: process.env.JWT_EXPIRES_IN || '24h' }
      );

      ctx.status = 201;
      ctx.body = {
        message: 'Usuario registrado exitosamente',
        user: user.toJSON(),
        token
      };
    } catch (error) {
      if (error instanceof ValidationError) {
        ctx.status = 400;
        ctx.body = {
          error: 'Validation Error',
          message: 'Error de validación',
          details: error.errors.map(err => ({
            field: err.path,
            message: err.message
          }))
        };
      } else {
        throw error;
      }
    }
  }

  // Login de usuario
  static async login(ctx) {
    try {
      const { username, password } = ctx.request.body;

      // Validar datos requeridos
      if (!username || !password) {
        logValidationError(
          ['Username y password son requeridos'],
          null,
          '/api/auth/login'
        );
        
        ctx.status = 400;
        ctx.body = {
          error: 'Validation Error',
          message: 'Username y password son requeridos'
        };
        return;
      }

      // Buscar usuario (por username o email)
      const user = await User.findOne({
        where: {
          $or: [
            { username },
            { email: username }
          ]
        }
      });

      if (!user) {
        logSecurity('Intento de login con usuario inexistente', {
          username,
          ip: ctx.ip,
          userAgent: ctx.get('User-Agent')
        });
        
        ctx.status = 401;
        ctx.body = {
          error: 'Authentication Error',
          message: 'Credenciales inválidas'
        };
        return;
      }

      // Verificar contraseña
      const isValidPassword = await user.validatePassword(password);
      if (!isValidPassword) {
        logSecurity('Intento de login con contraseña incorrecta', {
          userId: user.id,
          username: user.username,
          ip: ctx.ip,
          userAgent: ctx.get('User-Agent')
        });
        
        ctx.status = 401;
        ctx.body = {
          error: 'Authentication Error',
          message: 'Credenciales inválidas'
        };
        return;
      }

      // Verificar si el usuario está activo
      if (!user.isActive) {
        logSecurity('Intento de login con cuenta desactivada', {
          userId: user.id,
          username: user.username,
          ip: ctx.ip,
          userAgent: ctx.get('User-Agent')
        });
        
        ctx.status = 403;
        ctx.body = {
          error: 'Account Disabled',
          message: 'La cuenta está desactivada'
        };
        return;
      }

      // Actualizar último login
      await user.update({ lastLogin: new Date() });

      // Log de login exitoso
      logAuth('user_login', user.id, {
        username: user.username,
        role: user.role,
        ip: ctx.ip,
        userAgent: ctx.get('User-Agent')
      });

      // Generar token
      const token = jwt.sign(
        { 
          userId: user.id, 
          username: user.username, 
          role: user.role 
        },
        process.env.JWT_SECRET,
        { expiresIn: process.env.JWT_EXPIRES_IN || '24h' }
      );

      ctx.body = {
        message: 'Login exitoso',
        user: user.toJSON(),
        token
      };
    } catch (error) {
      throw error;
    }
  }

  // Obtener información del usuario actual
  static async me(ctx) {
    try {
      const userId = ctx.state.user.userId;
      
      const user = await User.findByPk(userId, {
        include: [
          {
            association: 'patientProfile',
            required: false
          }
        ]
      });

      if (!user) {
        ctx.status = 404;
        ctx.body = {
          error: 'Not Found',
          message: 'Usuario no encontrado'
        };
        return;
      }

      ctx.body = {
        user: user.toJSON()
      };
    } catch (error) {
      throw error;
    }
  }

  // Actualizar perfil del usuario
  static async updateProfile(ctx) {
    try {
      const userId = ctx.state.user.userId;
      const updateData = ctx.request.body;

      // Remover campos que no se pueden actualizar directamente
      delete updateData.id;
      delete updateData.username;
      delete updateData.password;
      delete updateData.role;
      delete updateData.createdAt;
      delete updateData.updatedAt;

      const user = await User.findByPk(userId);
      if (!user) {
        ctx.status = 404;
        ctx.body = {
          error: 'Not Found',
          message: 'Usuario no encontrado'
        };
        return;
      }

      await user.update(updateData);

      ctx.body = {
        message: 'Perfil actualizado exitosamente',
        user: user.toJSON()
      };
    } catch (error) {
      if (error instanceof ValidationError) {
        ctx.status = 400;
        ctx.body = {
          error: 'Validation Error',
          message: 'Error de validación',
          details: error.errors.map(err => ({
            field: err.path,
            message: err.message
          }))
        };
      } else {
        throw error;
      }
    }
  }

  // Cambiar contraseña
  static async changePassword(ctx) {
    try {
      const userId = ctx.state.user.userId;
      const { currentPassword, newPassword } = ctx.request.body;

      if (!currentPassword || !newPassword) {
        ctx.status = 400;
        ctx.body = {
          error: 'Validation Error',
          message: 'Contraseña actual y nueva contraseña son requeridas'
        };
        return;
      }

      const user = await User.findByPk(userId);
      if (!user) {
        ctx.status = 404;
        ctx.body = {
          error: 'Not Found',
          message: 'Usuario no encontrado'
        };
        return;
      }

      // Verificar contraseña actual
      const isValidPassword = await user.validatePassword(currentPassword);
      if (!isValidPassword) {
        ctx.status = 400;
        ctx.body = {
          error: 'Invalid Password',
          message: 'La contraseña actual es incorrecta'
        };
        return;
      }

      // Actualizar contraseña
      await user.update({ password: newPassword });

      ctx.body = {
        message: 'Contraseña actualizada exitosamente'
      };
    } catch (error) {
      throw error;
    }
  }

  // Logout (invalidar token)
  static async logout(ctx) {
    // En una implementación real, aquí se invalidaría el token
    // Por ahora solo retornamos un mensaje de éxito
    ctx.body = {
      message: 'Logout exitoso'
    };
  }
}

module.exports = AuthController;