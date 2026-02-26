// Importar todos los modelos
const User = require('./User');
const Patient = require('./Patient');
const Appointment = require('./Appointment');
const MedicalRecord = require('./MedicalRecord');
const Periodontogram = require('./Periodontogram');

// Definir relaciones

// User - Patient (Un usuario puede ser un paciente)
User.hasOne(Patient, {
  foreignKey: 'userId',
  as: 'patientProfile'
});
Patient.belongsTo(User, {
  foreignKey: 'userId',
  as: 'user'
});

// User - Appointment (Doctor)
User.hasMany(Appointment, {
  foreignKey: 'doctorId',
  as: 'doctorAppointments'
});
Appointment.belongsTo(User, {
  foreignKey: 'doctorId',
  as: 'doctor'
});

// User - Appointment (Creado por)
User.hasMany(Appointment, {
  foreignKey: 'createdById',
  as: 'createdAppointments'
});
Appointment.belongsTo(User, {
  foreignKey: 'createdById',
  as: 'createdBy'
});

// User - Appointment (Cancelado por)
User.hasMany(Appointment, {
  foreignKey: 'cancelledById',
  as: 'cancelledAppointments'
});
Appointment.belongsTo(User, {
  foreignKey: 'cancelledById',
  as: 'cancelledBy'
});

// Patient - Appointment
Patient.hasMany(Appointment, {
  foreignKey: 'patientId',
  as: 'appointments'
});
Appointment.belongsTo(Patient, {
  foreignKey: 'patientId',
  as: 'patient'
});

// Patient - MedicalRecord
Patient.hasMany(MedicalRecord, {
  foreignKey: 'patientId',
  as: 'medicalRecords'
});
MedicalRecord.belongsTo(Patient, {
  foreignKey: 'patientId',
  as: 'patient'
});

// User - MedicalRecord (Doctor)
User.hasMany(MedicalRecord, {
  foreignKey: 'doctorId',
  as: 'doctorMedicalRecords'
});
MedicalRecord.belongsTo(User, {
  foreignKey: 'doctorId',
  as: 'doctor'
});

// User - MedicalRecord (Creado por)
User.hasMany(MedicalRecord, {
  foreignKey: 'createdById',
  as: 'createdMedicalRecords'
});
MedicalRecord.belongsTo(User, {
  foreignKey: 'createdById',
  as: 'createdBy'
});

// Appointment - MedicalRecord
Appointment.hasMany(MedicalRecord, {
  foreignKey: 'appointmentId',
  as: 'medicalRecords'
});
MedicalRecord.belongsTo(Appointment, {
  foreignKey: 'appointmentId',
  as: 'appointment'
});

// Patient - Periodontogram
Patient.hasMany(Periodontogram, {
  foreignKey: 'patientId',
  as: 'periodontograms'
});
Periodontogram.belongsTo(Patient, {
  foreignKey: 'patientId',
  as: 'patient'
});

// User - Periodontogram (Doctor)
User.hasMany(Periodontogram, {
  foreignKey: 'doctorId',
  as: 'doctorPeriodontograms'
});
Periodontogram.belongsTo(User, {
  foreignKey: 'doctorId',
  as: 'doctor'
});

// User - Periodontogram (Creado por)
User.hasMany(Periodontogram, {
  foreignKey: 'createdById',
  as: 'createdPeriodontograms'
});
Periodontogram.belongsTo(User, {
  foreignKey: 'createdById',
  as: 'createdBy'
});

// Appointment - Periodontogram
Appointment.hasMany(Periodontogram, {
  foreignKey: 'appointmentId',
  as: 'periodontograms'
});
Periodontogram.belongsTo(Appointment, {
  foreignKey: 'appointmentId',
  as: 'appointment'
});

// Exportar todos los modelos
module.exports = {
  User,
  Patient,
  Appointment,
  MedicalRecord,
  Periodontogram
};