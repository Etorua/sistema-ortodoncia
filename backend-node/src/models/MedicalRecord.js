const { Model, DataTypes } = require('sequelize');
const { sequelize } = require('../config/database');

class MedicalRecord extends Model {}

MedicalRecord.init({
  id: {
    type: DataTypes.UUID,
    defaultValue: DataTypes.UUIDV4,
    primaryKey: true
  },
  patientId: {
    type: DataTypes.UUID,
    allowNull: false,
    references: {
      model: 'patients',
      key: 'id'
    },
    field: 'patient_id'
  },
  appointmentId: {
    type: DataTypes.UUID,
    allowNull: true,
    references: {
      model: 'appointments',
      key: 'id'
    },
    field: 'appointment_id'
  },
  recordType: {
    type: DataTypes.ENUM('general', 'dental', 'orthodontic', 'surgical', 'periodontal'),
    allowNull: false,
    defaultValue: 'general',
    field: 'record_type'
  },
  date: {
    type: DataTypes.DATE,
    allowNull: false,
    defaultValue: DataTypes.NOW
  },
  chiefComplaint: {
    type: DataTypes.TEXT,
    allowNull: true,
    field: 'chief_complaint'
  },
  historyOfPresentIllness: {
    type: DataTypes.TEXT,
    allowNull: true,
    field: 'history_of_present_illness'
  },
  medicalHistory: {
    type: DataTypes.TEXT,
    allowNull: true,
    field: 'medical_history'
  },
  dentalHistory: {
    type: DataTypes.TEXT,
    allowNull: true,
    field: 'dental_history'
  },
  familyHistory: {
    type: DataTypes.TEXT,
    allowNull: true,
    field: 'family_history'
  },
  socialHistory: {
    type: DataTypes.TEXT,
    allowNull: true,
    field: 'social_history'
  },
  allergies: {
    type: DataTypes.TEXT,
    allowNull: true
  },
  medications: {
    type: DataTypes.TEXT,
    allowNull: true
  },
  vitalSigns: {
    type: DataTypes.JSONB,
    allowNull: true,
    field: 'vital_signs'
  },
  extraoralExamination: {
    type: DataTypes.TEXT,
    allowNull: true,
    field: 'extraoral_examination'
  },
  intraoralExamination: {
    type: DataTypes.TEXT,
    allowNull: true,
    field: 'intraoral_examination'
  },
  periodontalExamination: {
    type: DataTypes.TEXT,
    allowNull: true,
    field: 'periodontal_examination'
  },
  occlusionAnalysis: {
    type: DataTypes.TEXT,
    allowNull: true,
    field: 'occlusion_analysis'
  },
  radiographicFindings: {
    type: DataTypes.TEXT,
    allowNull: true,
    field: 'radiographic_findings'
  },
  diagnosis: {
    type: DataTypes.TEXT,
    allowNull: true
  },
  differentialDiagnosis: {
    type: DataTypes.TEXT,
    allowNull: true,
    field: 'differential_diagnosis'
  },
  treatmentPlan: {
    type: DataTypes.TEXT,
    allowNull: true,
    field: 'treatment_plan'
  },
  prognosis: {
    type: DataTypes.ENUM('excellent', 'good', 'fair', 'poor', 'hopeless'),
    allowNull: true
  },
  treatmentProvided: {
    type: DataTypes.TEXT,
    allowNull: true,
    field: 'treatment_provided'
  },
  prescriptions: {
    type: DataTypes.TEXT,
    allowNull: true
  },
  recommendations: {
    type: DataTypes.TEXT,
    allowNull: true
  },
  followUpInstructions: {
    type: DataTypes.TEXT,
    allowNull: true,
    field: 'follow_up_instructions'
  },
  nextAppointment: {
    type: DataTypes.DATE,
    allowNull: true,
    field: 'next_appointment'
  },
  doctorId: {
    type: DataTypes.UUID,
    allowNull: false,
    references: {
      model: 'users',
      key: 'id'
    },
    field: 'doctor_id'
  },
  createdById: {
    type: DataTypes.UUID,
    allowNull: true,
    references: {
      model: 'users',
      key: 'id'
    },
    field: 'created_by_id'
  },
  status: {
    type: DataTypes.ENUM('draft', 'completed', 'reviewed', 'archived'),
    allowNull: false,
    defaultValue: 'draft'
  },
  notes: {
    type: DataTypes.TEXT,
    allowNull: true
  }
}, {
  sequelize,
  modelName: 'MedicalRecord',
  tableName: 'medical_records'
});

module.exports = MedicalRecord;