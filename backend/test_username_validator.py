#!/usr/bin/env python
"""
Script para probar el validador de username personalizado
"""
import os
import sys
import django

# Configurar Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
django.setup()

from apps.authentication.models import User
from django.core.exceptions import ValidationError

def test_username_validation():
    """Prueba el validador de username personalizado"""
    print("=== Prueba de validación de username ===")
    
    # Casos de prueba
    test_cases = [
        ('admin123', True, 'Username normal'),
        ('juan.perez', True, 'Username con punto'),
        ('maria@gmail', True, 'Username con @'),
        ('pedro-lopez', True, 'Username con guión'),
        ('ana_garcia', True, 'Username con guión bajo'),
        ('carlos+dev', True, 'Username con +'),
        ('dr luis', True, 'Username con espacio'),
        ('josé_maría', True, 'Username con acentos'),
        ('user#123', False, 'Username con # (no permitido)'),
        ('user$money', False, 'Username con $ (no permitido)'),
        ('test%user', False, 'Username con % (no permitido)'),
    ]
    
    for username, should_be_valid, description in test_cases:
        try:
            # Crear instancia temporal para probar validación
            user = User(username=username, email=f'{username}@test.com')
            user.full_clean()  # Esto ejecuta las validaciones
            
            if should_be_valid:
                print(f"✅ {description}: '{username}' - VÁLIDO (como esperado)")
            else:
                print(f"❌ {description}: '{username}' - VÁLIDO (pero debería ser inválido)")
                
        except ValidationError as e:
            if not should_be_valid:
                print(f"✅ {description}: '{username}' - INVÁLIDO (como esperado)")
                print(f"   Error: {e.message_dict.get('username', [''])[0]}")
            else:
                print(f"❌ {description}: '{username}' - INVÁLIDO (pero debería ser válido)")
                print(f"   Error: {e.message_dict.get('username', [''])[0]}")
        except Exception as e:
            print(f"❌ {description}: '{username}' - ERROR INESPERADO: {e}")

if __name__ == '__main__':
    test_username_validation()