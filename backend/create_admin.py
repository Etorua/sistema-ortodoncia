#!/usr/bin/env python
import os
import sys
import django

# Configurar Django
sys.path.append('c:\\Users\\Dell Inspirion 3505\\Desktop\\MDA Ortodoncia\\sistema-ortodoncia\\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import authenticate
from apps.authentication.models import User

def create_admin_user():
    print("🔧 Creando usuario administrador...")
    
    # Eliminar usuario existente si existe
    try:
        existing_user = User.objects.get(username='admin')
        existing_user.delete()
        print("❌ Usuario existente eliminado")
    except User.DoesNotExist:
        print("ℹ️ No hay usuario existente")
    
    # Crear nuevo usuario
    user = User.objects.create_user(
        username='admin',
        email='admin@sistema-ortodoncia.com',
        password='admin123',
        first_name='Administrador',
        last_name='Sistema',
        role='admin'
    )
    user.is_staff = True
    user.is_superuser = True
    user.is_active = True
    user.save()
    
    print(f"✅ Usuario creado:")
    print(f"   Username: {user.username}")
    print(f"   Email: {user.email}")
    print(f"   Is active: {user.is_active}")
    print(f"   Is staff: {user.is_staff}")
    print(f"   Is superuser: {user.is_superuser}")
    print(f"   Role: {user.role}")
    
    # Verificar autenticación
    print("\n🔐 Verificando autenticación...")
    
    # Test 1: Autenticación con username
    auth_user = authenticate(username='admin', password='admin123')
    print(f"Auth con username 'admin': {'✅ OK' if auth_user else '❌ FAIL'}")
    
    # Test 2: Verificar password manualmente
    if user.check_password('admin123'):
        print("✅ Password válido manualmente")
    else:
        print("❌ Password inválido manualmente")
    
    print(f"\n🎯 CREDENCIALES PARA LOGIN:")
    print(f"   Usuario: admin@sistema-ortodoncia.com")
    print(f"   Contraseña: admin123")

if __name__ == '__main__':
    create_admin_user()