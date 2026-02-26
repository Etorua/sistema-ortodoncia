const { Model, DataTypes } = require('sequelize');
const { sequelize } = require('../config/database');

class Appointment extends Model {
  get formattedDate() {
    return this.appointmentDate.toLocaleDateString('es-MX');
  }

  get formattedTime() {
    return this.appointmentTime;
  }

  get duration() {
    if (!this.startTime || !this.endTime) return null;
    
    const start = new Date(`1970-01-01T${this.startTime}`);
    const end = new Date(`1970-01-01T${this.endTime}`);
    const diffMs = end - start;
    const diffMins = Math.floor(diffMs / 60000);
    
    return diffMins;
  }
}

Appointment.init({
  id: {
    type: DataTypes.UUID,
    defaultValue: DataTypes.UUIDV4,
    primaryKey: true
  },
  appointmentId: {
    type: DataTypes.STRING(20),
    allowNull: false,
    unique: true,
    field: 'appointment_id'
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
  doctorId: {
    type: DataTypes.UUID,
    allowNull: false,
    references: {
      model: 'users',
      key: 'id'
    },
    field: 'doctor_id'
  },
  appointmentDate: {
    type: DataTypes.DATEONLY,
    allowNull: false,
    field: 'appointment_date'
  },
  appointmentTime: {
    type: DataTypes.TIME,
    allowNull: false,
    field: 'appointment_time'
  },
  endTime: {
    type: DataTypes.TIME,
    allowNull: true,
    field: 'end_time'
  },
  type: {
    type: DataTypes.ENUM(
      'consultation', 'cleaning', 'extraction', 'filling', 
      'root_canal', 'orthodontics', 'surgery', 'emergency', 'follow_up'
    ),
    allowNull: false,
    defaultValue: 'consultation'
  },
  status: {
    type: DataTypes.ENUM('scheduled', 'confirmed', 'in_progress', 'completed', 'cancelled', 'no_show'),
    allowNull: false,
    defaultValue: 'scheduled'
  },
  priority: {
    type: DataTypes.ENUM('low', 'normal', 'high', 'urgent'),
    allowNull: false,
    defaultValue: 'normal'
  },
  reason: {
    type: DataTypes.TEXT,
    allowNull: true
  },
  notes: {
    type: DataTypes.TEXT,
    allowNull: true
  },
  symptoms: {
    type: DataTypes.TEXT,
    allowNull: true
  },
  diagnosis: {
    type: DataTypes.TEXT,
    allowNull: true
  },
  treatment: {
    type: DataTypes.TEXT,
    allowNull: true
  },
  prescriptions: {
    type: DataTypes.TEXT,
    allowNull: true
  },
  cost: {
    type: DataTypes.DECIMAL(10, 2),
    allowNull: true
  },
  paid: {
    type: DataTypes.DECIMAL(10, 2),
    allowNull: true,
    defaultValue: 0
  },
  paymentStatus: {
    type: DataTypes.ENUM('pending', 'partial', 'paid'),
    allowNull: false,
    defaultValue: 'pending',
    field: 'payment_status'
  },
  paymentMethod: {
    type: DataTypes.ENUM('cash', 'card', 'transfer', 'check'),
    allowNull: true,
    field: 'payment_method'
  },
  reminderSent: {
    type: DataTypes.BOOLEAN,
    allowNull: false,
    defaultValue: false,
    field: 'reminder_sent'
  },
  followUpDate: {
    type: DataTypes.DATE,
    allowNull: true,
    field: 'follow_up_date'
  },
  followUpNotes: {
    type: DataTypes.TEXT,
    allowNull: true,
    field: 'follow_up_notes'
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
  cancelledById: {
    type: DataTypes.UUID,
    allowNull: true,
    references: {
      model: 'users',
      key: 'id'
    },
    field: 'cancelled_by_id'
  },
  cancelledAt: {
    type: DataTypes.DATE,
    allowNull: true,
    field: 'cancelled_at'
  },
  cancellationReason: {
    type: DataTypes.TEXT,
    allowNull: true,
    field: 'cancellation_reason'
  }
}, {
  sequelize,
  modelName: 'Appointment',
  tableName: 'appointments',
  hooks: {
    beforeCreate: async (appointment) => {
      if (!appointment.appointmentId) {
        const today = new Date();
        const dateStr = today.toISOString().slice(0, 10).replace(/-/g, '');
        const count = await Appointment.count({
          where: {
            appointmentDate: appointment.appointmentDate
          }
        });
        appointment.appointmentId = `CITA${dateStr}${String(count + 1).padStart(3, '0')}`;
      }
    }
  }
});

module.exports = Appointment;