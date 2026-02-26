#!/usr/bin/env node

/**
 * Script para instalar dependencias y configurar el proyecto
 */

const { execSync } = require('child_process');
const fs = require('fs');
const path = require('path');

console.log('🚀 Configurando Sistema de Ortodoncia MDA - Backend Node.js\n');

// Verificar Node.js version
const nodeVersion = process.version;
const requiredVersion = 'v16';

if (nodeVersion < requiredVersion) {
  console.error(`❌ Requiere Node.js ${requiredVersion} o superior. Versión actual: ${nodeVersion}`);
  process.exit(1);
}

console.log(`✅ Node.js ${nodeVersion} detectado\n`);

try {
  // Instalar dependencias
  console.log('📦 Instalando dependencias...');
  execSync('npm install', { stdio: 'inherit' });
  console.log('✅ Dependencias instaladas\n');

  // Copiar archivo .env si no existe
  const envPath = '.env';
  const envExamplePath = '.env.example';
  
  if (!fs.existsSync(envPath) && fs.existsSync(envExamplePath)) {
    fs.copyFileSync(envExamplePath, envPath);
    console.log('✅ Archivo .env creado desde .env.example');
    console.log('⚠️  Recuerda configurar las variables de entorno en .env\n');
  }

  // Crear directorio de uploads
  const uploadsDir = 'uploads';
  if (!fs.existsSync(uploadsDir)) {
    fs.mkdirSync(uploadsDir, { recursive: true });
    console.log('✅ Directorio uploads creado\n');
  }

  console.log('🎉 Configuración completada!\n');
  console.log('📋 Próximos pasos:');
  console.log('1. Configura tu base de datos PostgreSQL');
  console.log('2. Edita el archivo .env con tus credenciales');
  console.log('3. Ejecuta: node install.js');
  console.log('4. Inicia el servidor: npm run dev\n');

} catch (error) {
  console.error('❌ Error durante la configuración:', error.message);
  process.exit(1);
}