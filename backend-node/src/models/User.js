const { Model, DataTypes } = require('sequelize');
const bcrypt = require('bcryptjs');
const { sequelize } = require('../config/database');

class User extends Model {
  // Método para verificar contraseña
  async validatePassword(password) {
    return await bcrypt.compare(password, this.password);
  }

  // Método para obtener datos públicos del usuario
  toJSON() {
    const values = { ...this.get() };
    delete values.password;
    return values;
  }

  // Propiedades computadas
  get fullName() {
    return `${this.firstName} ${this.lastName}`.trim();
  }

  get isDoctor() {
    return this.role === 'doctor';
  }

  get isPatient() {
    return this.role === 'patient';
  }

  get isAdmin() {
    return this.role === 'admin';
  }
}

User.init({
  id: {
    type: DataTypes.UUID,
    defaultValue: DataTypes.UUIDV4,
    primaryKey: true
  },
  username: {
    type: DataTypes.STRING(150),
    allowNull: false,
    unique: true,
    validate: {
      notEmpty: true,
      len: [3, 150]
    }
  },
  email: {
    type: DataTypes.STRING(254),
    allowNull: false,
    unique: true,
    validate: {
      isEmail: true,
      notEmpty: true
    }
  },
  password: {
    type: DataTypes.STRING(128),
    allowNull: false,
    validate: {
      notEmpty: true,
      len: [6, 128]
    }
  },
  firstName: {
    type: DataTypes.STRING(150),
    allowNull: true,
    field: 'first_name'
  },
  lastName: {
    type: DataTypes.STRING(150),
    allowNull: true,
    field: 'last_name'
  },
  role: {
    type: DataTypes.ENUM('admin', 'doctor', 'receptionist', 'patient'),
    allowNull: false,
    defaultValue: 'patient'
  },
  profilePicture: {
    type: DataTypes.STRING(255),
    allowNull: true,
    field: 'profile_picture'
  },
  birthDate: {
    type: DataTypes.DATEONLY,
    allowNull: true,
    field: 'birth_date'
  },
  gender: {
    type: DataTypes.ENUM('M', 'F', 'O'),
    allowNull: true
  },
  phone: {
    type: DataTypes.STRING(20),
    allowNull: true
  },
  mobile: {
    type: DataTypes.STRING(20),
    allowNull: true
  },
  emergencyContactName: {
    type: DataTypes.STRING(200),
    allowNull: true,
    field: 'emergency_contact_name'
  },
  emergencyContactPhone: {
    type: DataTypes.STRING(20),
    allowNull: true,
    field: 'emergency_contact_phone'
  },
  street: {
    type: DataTypes.STRING(200),
    allowNull: true
  },
  neighborhood: {
    type: DataTypes.STRING(100),
    allowNull: true
  },
  city: {
    type: DataTypes.STRING(100),
    allowNull: true
  },
  state: {
    type: DataTypes.STRING(100),
    allowNull: true
  },
  postalCode: {
    type: DataTypes.STRING(10),
    allowNull: true,
    field: 'postal_code'
  },
  country: {
    type: DataTypes.STRING(100),
    allowNull: true,
    defaultValue: 'México'
  },
  professionalLicense: {
    type: DataTypes.STRING(50),
    allowNull: true,
    field: 'professional_license'
  },
  receiveNotifications: {
    type: DataTypes.BOOLEAN,
    allowNull: false,
    defaultValue: true,
    field: 'receive_notifications'
  },
  language: {
    type: DataTypes.STRING(10),
    allowNull: false,
    defaultValue: 'es'
  },
  timezone: {
    type: DataTypes.STRING(50),
    allowNull: false,
    defaultValue: 'America/Mexico_City'
  },
  isActive: {
    type: DataTypes.BOOLEAN,
    allowNull: false,
    defaultValue: true,
    field: 'is_active'
  },
  lastLogin: {
    type: DataTypes.DATE,
    allowNull: true,
    field: 'last_login'
  }
}, {
  sequelize,
  modelName: 'User',
  tableName: 'users',
  hooks: {
    beforeCreate: async (user) => {
      if (user.password) {
        const salt = await bcrypt.genSalt(12);
        user.password = await bcrypt.hash(user.password, salt);
      }
    },
    beforeUpdate: async (user) => {
      if (user.changed('password')) {
        const salt = await bcrypt.genSalt(12);
        user.password = await bcrypt.hash(user.password, salt);
      }
    }
  }
});

module.exports = User;