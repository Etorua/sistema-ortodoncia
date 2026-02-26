#!/usr/bin/env python
import os
import sys
import django

# Configurar Django
sys.path.append('c:\\Users\\Dell Inspirion 3505\\Desktop\\MDA Ortodoncia\\sistema-ortodoncia\\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.utils import timezone
from datetime import datetime, timedelta
from apps.authentication.models import User
from apps.patients.models import Patient
from apps.appointments.models import Appointment, AppointmentType, Room

def create_sample_data():
    print("🔧 Creando datos de ejemplo para el dashboard...")
    
    # Crear usuario doctor si no existe
    try:
        doctor = User.objects.get(username='doctor')
    except User.DoesNotExist:
        doctor = User.objects.create_user(
            username='doctor',
            email='doctor@sistema-ortodoncia.com',
            password='doctor123',
            first_name='Dr. Juan',
            last_name='Pérez',
            role='doctor'
        )
        print("✅ Doctor creado")
    
    # Crear paciente de prueba si no existe
    try:
        patient_user = User.objects.get(username='paciente1')
    except User.DoesNotExist:
        patient_user = User.objects.create_user(
            username='paciente1',
            email='paciente1@email.com',
            password='paciente123',
            first_name='María',
            last_name='González',
            role='patient'
        )
        print("✅ Usuario paciente creado")
    
    # Crear perfil de paciente
    try:
        patient = Patient.objects.get(user=patient_user)
    except Patient.DoesNotExist:
        patient = Patient.objects.create(
            user=patient_user,
            medical_history='Sin antecedentes relevantes',
            allergies='Ninguna conocida',
            referred_by='Dr. Smith'
        )
        print("✅ Perfil de paciente creado")
    
    # Crear tipo de cita
    appointment_type, created = AppointmentType.objects.get_or_create(
        name='Consulta General',
        defaults={
            'description': 'Consulta general de revisión',
            'duration': 30,
            'color': '#2196f3'
        }
    )
    if created:
        print("✅ Tipo de cita creado")
    
    # Crear sala
    room, created = Room.objects.get_or_create(
        name='Consultorio 1',
        defaults={
            'description': 'Consultorio principal',
            'capacity': 3,
            'equipment': 'Sillón dental, lámpara, equipo básico'
        }
    )
    if created:
        print("✅ Sala creada")
    
    # Crear cita para hoy
    today = timezone.now().date()
    start_time = timezone.now().replace(hour=14, minute=0, second=0, microsecond=0)
    
    appointment, created = Appointment.objects.get_or_create(
        patient=patient,
        doctor=doctor,
        appointment_date=today,
        start_time=start_time.time(),
        defaults={
            'appointment_type': appointment_type,
            'room': room,
            'title': 'Consulta de revisión',
            'description': 'Consulta general de rutina',
            'end_time': (start_time + timedelta(minutes=30)).time(),
            'status': 'scheduled'
        }
    )
    if created:
        print("✅ Cita creada para hoy")
    
    print("\n🎯 Datos de ejemplo creados exitosamente!")
    print(f"   - Doctor: {doctor.get_full_name()}")
    print(f"   - Paciente: {patient.user.get_full_name()}")
    print(f"   - Cita: {appointment.title} - {appointment.start_time}")

if __name__ == '__main__':
    create_sample_data()