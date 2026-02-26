const { Model, DataTypes } = require('sequelize');
const { sequelize } = require('../config/database');

class Periodontogram extends Model {
  // Método para calcular estadísticas del periodontograma
  calculateStats() {
    if (!this.measurements) return null;
    
    const measurements = typeof this.measurements === 'string' 
      ? JSON.parse(this.measurements) 
      : this.measurements;
    
    let totalDepth = 0;
    let deepPockets = 0;
    let bleedingPoints = 0;
    let mobilityPoints = 0;
    let totalPoints = 0;
    
    Object.values(measurements).forEach(tooth => {
      if (tooth.surfaces) {
        Object.values(tooth.surfaces).forEach(surface => {
          totalPoints++;
          if (surface.depth) totalDepth += surface.depth;
          if (surface.depth >= 4) deepPockets++;
          if (surface.bleeding) bleedingPoints++;
          if (surface.mobility > 0) mobilityPoints++;
        });
      }
    });
    
    return {
      averageDepth: totalPoints > 0 ? (totalDepth / totalPoints).toFixed(2) : 0,
      deepPockets,
      bleedingPercentage: totalPoints > 0 ? ((bleedingPoints / totalPoints) * 100).toFixed(1) : 0,
      mobilityPercentage: totalPoints > 0 ? ((mobilityPoints / totalPoints) * 100).toFixed(1) : 0,
      totalPoints
    };
  }
}

Periodontogram.init({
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
  doctorId: {
    type: DataTypes.UUID,
    allowNull: false,
    references: {
      model: 'users',
      key: 'id'
    },
    field: 'doctor_id'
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
  date: {
    type: DataTypes.DATE,
    allowNull: false,
    defaultValue: DataTypes.NOW
  },
  type: {
    type: DataTypes.ENUM('initial', 'maintenance', 'post_treatment', 'emergency'),
    allowNull: false,
    defaultValue: 'initial'
  },
  measurements: {
    type: DataTypes.JSONB,
    allowNull: false,
    defaultValue: {}
  },
  generalNotes: {
    type: DataTypes.TEXT,
    allowNull: true,
    field: 'general_notes'
  },
  clinicalFindings: {
    type: DataTypes.TEXT,
    allowNull: true,
    field: 'clinical_findings'
  },
  diagnosis: {
    type: DataTypes.TEXT,
    allowNull: true
  },
  riskFactors: {
    type: DataTypes.JSONB,
    allowNull: true,
    field: 'risk_factors'
  },
  treatmentPlan: {
    type: DataTypes.TEXT,
    allowNull: true,
    field: 'treatment_plan'
  },
  homeCarePlan: {
    type: DataTypes.TEXT,
    allowNull: true,
    field: 'home_care_plan'
  },
  nextVisitDate: {
    type: DataTypes.DATE,
    allowNull: true,
    field: 'next_visit_date'
  },
  status: {
    type: DataTypes.ENUM('in_progress', 'completed', 'reviewed'),
    allowNull: false,
    defaultValue: 'in_progress'
  },
  overallRiskLevel: {
    type: DataTypes.ENUM('low', 'moderate', 'high'),
    allowNull: true,
    field: 'overall_risk_level'
  },
  bleedingIndex: {
    type: DataTypes.DECIMAL(5, 2),
    allowNull: true,
    field: 'bleeding_index'
  },
  plaqueIndex: {
    type: DataTypes.DECIMAL(5, 2),
    allowNull: true,
    field: 'plaque_index'
  },
  probeDepthAvg: {
    type: DataTypes.DECIMAL(4, 2),
    allowNull: true,
    field: 'probe_depth_avg'
  },
  attachmentLossAvg: {
    type: DataTypes.DECIMAL(4, 2),
    allowNull: true,
    field: 'attachment_loss_avg'
  },
  createdById: {
    type: DataTypes.UUID,
    allowNull: true,
    references: {
      model: 'users',
      key: 'id'
    },
    field: 'created_by_id'
  }
}, {
  sequelize,
  modelName: 'Periodontogram',
  tableName: 'periodontograms'
});

module.exports = Periodontogram;