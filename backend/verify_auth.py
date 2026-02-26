#!/usr/bin/env python
import os
import sys
import django

# Configurar Django
sys.path.append('/'.join(os.path.abspath(__file__).split('/')[:-1]))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
django.setup()

from apps.authentication.models import User
from django.contrib.auth import authenticate

# Verificar usuario
try:
    user = User.objects.get(email='admin@sistema-ortodoncia.com')
    print("✅ Usuario encontrado:")
    print(f"  Username: {user.username}")
    print(f"  Email: {user.email}")
    print(f"  Is active: {user.is_active}")
    print(f"  Is superuser: {user.is_superuser}")
    print(f"  Is staff: {user.is_staff}")
    
    # Verificar password
    password_ok = user.check_password('123456')
    print(f"  Password '123456' válido: {password_ok}")
    
    # Probar autenticación con username
    auth_username = authenticate(username=user.username, password='123456')
    print(f"  Auth con username: {'✅ OK' if auth_username else '❌ FAIL'}")
    
    # Probar autenticación con email
    auth_email = authenticate(username=user.email, password='123456')
    print(f"  Auth con email: {'✅ OK' if auth_email else '❌ FAIL'}")
    
    print(f"\n📋 USERNAME_FIELD configurado como: {User.USERNAME_FIELD}")
    
    # Resetear password para estar seguros
    user.set_password('admin123')
    user.save()
    
    print("\n🔄 Password reseteado a 'admin123'")
    
    # Verificar nueva password
    new_auth = authenticate(username=user.email, password='admin123')
    print(f"Auth con nueva password: {'✅ OK' if new_auth else '❌ FAIL'}")
    
    print("\n🎯 CREDENCIALES FINALES:")
    print(f"   Email: {user.email}")
    print(f"   Password: admin123")
    
except User.DoesNotExist:
    print("❌ Usuario no encontrado")
except Exception as e:
    print(f"❌ Error: {e}")