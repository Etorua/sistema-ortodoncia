#!/usr/bin/env node

/**
 * Script de instalación para el backend Node.js
 * Este script configura la base de datos y crea datos iniciales
 */

require('dotenv').config();
const { setupDatabase } = require('./src/config/database');
const { User, Patient } = require('./src/models');

async function installDatabase() {
  console.log('🚀 Iniciando instalación del backend...');
  
  try {
    // Configurar base de datos
    await setupDatabase();
    console.log('✅ Base de datos configurada');

    // Crear usuario administrador por defecto
    const adminExists = await User.findOne({ where: { username: 'admin' } });
    
    if (!adminExists) {
      const admin = await User.create({
        username: 'admin',
        email: 'admin@mda-ortodoncia.com',
        password: 'admin123',
        firstName: 'Administrador',
        lastName: 'Sistema',
        role: 'admin',
        isActive: true
      });
      
      console.log('✅ Usuario administrador creado');
      console.log('   Username: admin');
      console.log('   Password: admin123');
      console.log('   Email: admin@mda-ortodoncia.com');
    } else {
      console.log('ℹ️  Usuario administrador ya existe');
    }

    // Crear doctor de ejemplo
    const doctorExists = await User.findOne({ where: { username: 'dr.lopez' } });
    
    if (!doctorExists) {
      const doctor = await User.create({
        username: 'dr.lopez',
        email: 'dr.lopez@mda-ortodoncia.com',
        password: 'doctor123',
        firstName: 'Luis',
        lastName: 'López García',
        role: 'doctor',
        professionalLicense: 'CED123456',
        phone: '555-1234',
        isActive: true
      });
      
      console.log('✅ Doctor de ejemplo creado');
      console.log('   Username: dr.lopez');
      console.log('   Password: doctor123');
    } else {
      console.log('ℹ️  Doctor de ejemplo ya existe');
    }

    // Crear paciente de ejemplo
    const patientUserExists = await User.findOne({ where: { username: 'paciente.demo' } });
    
    if (!patientUserExists) {
      const patientUser = await User.create({
        username: 'paciente.demo',
        email: 'paciente@example.com',
        password: 'patient123',
        firstName: 'María',
        lastName: 'González',
        role: 'patient',
        phone: '555-5678',
        isActive: true
      });

      const patient = await Patient.create({
        userId: patientUser.id,
        firstName: 'María',
        lastName: 'González',
        birthDate: '1990-05-15',
        gender: 'F',
        bloodType: 'O+',
        emergencyContactName: 'Juan González',
        emergencyContactPhone: '555-9999',
        emergencyContactRelation: 'Esposo'
      });

      console.log('✅ Paciente de ejemplo creado');
      console.log('   Username: paciente.demo');
      console.log('   Password: patient123');
    } else {
      console.log('ℹ️  Paciente de ejemplo ya existe');
    }

    console.log('\n🎉 Instalación completada exitosamente!');
    console.log('🌍 Puedes iniciar el servidor con: npm run dev');
    console.log('📍 El servidor estará disponible en: http://localhost:3000');
    console.log('🏥 API Health check: http://localhost:3000/api/health');
    
  } catch (error) {
    console.error('❌ Error durante la instalación:', error);
    process.exit(1);
  }
}

// Ejecutar instalación si se llama directamente
if (require.main === module) {
  installDatabase().then(() => {
    process.exit(0);
  });
}

module.exports = { installDatabase };