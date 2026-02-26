#!/usr/bin/env python
"""
Script para probar los formularios personalizados de usuario
"""
import os
import sys
import django

# Configurar Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
django.setup()

from apps.authentication.forms import CustomUserCreationForm
from apps.authentication.models import User

def test_custom_forms():
    """Prueba los formularios personalizados"""
    print("=== Prueba de formularios personalizados ===")
    
    # Casos de prueba para nombres de usuario
    test_cases = [
        {
            'username': 'dr luis',
            'email': 'dr.luis@clinica.com',
            'password1': 'testpass123',
            'password2': 'testpass123',
            'first_name': 'Luis',
            'last_name': 'García',
            'role': 'doctor'
        },
        {
            'username': 'maría josé',
            'email': 'maria.jose@example.com',
            'password1': 'testpass123',
            'password2': 'testpass123',
            'first_name': 'María José',
            'last_name': 'Rodríguez',
            'role': 'patient'
        },
        {
            'username': 'juan.admin',
            'email': 'juan@admin.com',
            'password1': 'testpass123',
            'password2': 'testpass123',
            'first_name': 'Juan',
            'last_name': 'Pérez',
            'role': 'admin'
        }
    ]
    
    for i, data in enumerate(test_cases, 1):
        print(f"\n--- Caso {i}: {data['username']} ---")
        
        # Verificar que el usuario no exista ya
        if User.objects.filter(username=data['username']).exists():
            User.objects.filter(username=data['username']).delete()
            print(f"Usuario existente eliminado: {data['username']}")
        
        # Probar el formulario
        form = CustomUserCreationForm(data=data)
        
        if form.is_valid():
            try:
                user = form.save()
                print(f"✅ Usuario creado exitosamente: {user}")
                print(f"   - Username: '{user.username}'")
                print(f"   - Email: {user.email}")
                print(f"   - Rol: {user.get_role_display()}")
                
                # Limpiar - eliminar el usuario de prueba
                user.delete()
                print(f"   - Usuario de prueba eliminado")
                
            except Exception as e:
                print(f"❌ Error al guardar usuario: {e}")
        else:
            print(f"❌ Formulario inválido:")
            for field, errors in form.errors.items():
                print(f"   - {field}: {', '.join(errors)}")

    print("\n=== Fin de pruebas ===")

if __name__ == '__main__':
    test_custom_forms()