const { Model, DataTypes } = require('sequelize');
const { sequelize } = require('../config/database');

class Patient extends Model {
  get fullName() {
    return `${this.firstName} ${this.lastName}`.trim();
  }

  get age() {
    if (!this.birthDate) return null;
    const today = new Date();
    const birthDate = new Date(this.birthDate);
    let age = today.getFullYear() - birthDate.getFullYear();
    const monthDiff = today.getMonth() - birthDate.getMonth();
    
    if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birthDate.getDate())) {
      age--;
    }
    
    return age;
  }
}

Patient.init({
  id: {
    type: DataTypes.UUID,
    defaultValue: DataTypes.UUIDV4,
    primaryKey: true
  },
  userId: {
    type: DataTypes.UUID,
    allowNull: false,
    references: {
      model: 'users',
      key: 'id'
    },
    field: 'user_id'
  },
  patientCode: {
    type: DataTypes.STRING(20),
    allowNull: false,
    unique: true,
    field: 'patient_code'
  },
  firstName: {
    type: DataTypes.STRING(100),
    allowNull: false,
    field: 'first_name'
  },
  lastName: {
    type: DataTypes.STRING(100),
    allowNull: false,
    field: 'last_name'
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
  bloodType: {
    type: DataTypes.ENUM('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'),
    allowNull: true,
    field: 'blood_type'
  },
  allergies: {
    type: DataTypes.TEXT,
    allowNull: true
  },
  chronicDiseases: {
    type: DataTypes.TEXT,
    allowNull: true,
    field: 'chronic_diseases'
  },
  currentMedications: {
    type: DataTypes.TEXT,
    allowNull: true,
    field: 'current_medications'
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
  emergencyContactRelation: {
    type: DataTypes.STRING(50),
    allowNull: true,
    field: 'emergency_contact_relation'
  },
  insurance: {
    type: DataTypes.STRING(100),
    allowNull: true
  },
  insuranceNumber: {
    type: DataTypes.STRING(50),
    allowNull: true,
    field: 'insurance_number'
  },
  referredBy: {
    type: DataTypes.STRING(200),
    allowNull: true,
    field: 'referred_by'
  },
  notes: {
    type: DataTypes.TEXT,
    allowNull: true
  },
  isActive: {
    type: DataTypes.BOOLEAN,
    allowNull: false,
    defaultValue: true,
    field: 'is_active'
  }
}, {
  sequelize,
  modelName: 'Patient',
  tableName: 'patients',
  hooks: {
    beforeCreate: async (patient) => {
      if (!patient.patientCode) {
        // Generar código de paciente único
        const count = await Patient.count();
        patient.patientCode = `PAT${String(count + 1).padStart(6, '0')}`;
      }
    }
  }
});

module.exports = Patient;