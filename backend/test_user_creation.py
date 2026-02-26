#!/usr/bin/env python
"""
Script para probar la creación de usuarios y diagnosticar problemas
"""
import os
import sys
import django

# Configurar Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
django.setup()

from apps.authentication.models import User
from django.contrib.auth.forms import UserCreationForm
from django.contrib.admin.sites import site

def test_user_creation():
    """Prueba la creación de usuarios"""
    print("=== Prueba de creación de usuarios ===")
    
    # Intentar crear usuario con datos mínimos
    try:
        user_data = {
            'username': 'test_admin_user',
            'email': 'test_admin@example.com',
            'password': 'testpass123',
            'first_name': 'Test',
            'last_name': 'Admin',
            'role': 'patient'
        }
        
        user = User.objects.create_user(**user_data)
        print(f"✅ Usuario creado exitosamente: {user}")
        
        # Eliminar el usuario de prueba
        user.delete()
        print("✅ Usuario de prueba eliminado")
        
    except Exception as e:
        print(f"❌ Error al crear usuario: {e}")
    
    # Verificar configuración del admin
    print("\n=== Verificando configuración del admin ===")
    try:
        from apps.authentication.admin import UserAdmin
        admin_instance = UserAdmin(User, site)
        
        # Verificar fieldsets
        print("✅ Fieldsets del admin:")
        for fieldset in admin_instance.fieldsets:
            print(f"  - {fieldset[0]}: {fieldset[1]['fields']}")
        
        print("✅ Add fieldsets del admin:")
        for fieldset in admin_instance.add_fieldsets:
            print(f"  - {fieldset[0]}: {fieldset[1]['fields']}")
            
    except Exception as e:
        print(f"❌ Error en configuración del admin: {e}")
    
    # Verificar campos del modelo
    print("\n=== Verificando campos del modelo User ===")
    try:
        user_fields = [field.name for field in User._meta.get_fields()]
        print(f"✅ Campos disponibles: {user_fields}")
        
        # Verificar campos requeridos
        required_fields = [field.name for field in User._meta.get_fields() 
                          if hasattr(field, 'blank') and not field.blank and not field.null]
        print(f"✅ Campos requeridos: {required_fields}")
        
    except Exception as e:
        print(f"❌ Error al verificar campos: {e}")

if __name__ == '__main__':
    test_user_creation()