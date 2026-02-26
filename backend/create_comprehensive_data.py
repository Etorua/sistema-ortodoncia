#!/usr/bin/env python
"""
Script para poblar la base de datos con datos de ejemplo más completos
"""
import os
import sys
import django
from datetime import datetime, timedelta, time
from django.utils import timezone
from decimal import Decimal
import random

# Configurar Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
django.setup()

from apps.authentication.models import User
from apps.patients.models import Patient
from apps.appointments.models import Appointment, AppointmentType

def create_comprehensive_sample_data():
    """Crear datos de ejemplo más completos"""
    
    print("🔧 Creando datos de ejemplo completos...")
    
    # Crear tipos de citas si no existen
    appointment_types = [
        'Consulta General', 'Limpieza Dental', 'Endodoncia', 
        'Ortodoncia', 'Extracción', 'Implante', 'Blanqueamiento'
    ]
    
    for type_name in appointment_types:
        appointment_type, created = AppointmentType.objects.get_or_create(
            name=type_name,
            defaults={'duration': 60, 'description': f'Cita de {type_name}'}
        )
        if created:
            print(f"✅ Tipo de cita creado: {type_name}")
    
    # Crear doctores como usuarios con rol 'doctor'
    doctors_data = [
        {'email': 'dr.juan.perez@clinic.com', 'first_name': 'Juan', 'last_name': 'Pérez', 'specialty': 'Odontología General'},
        {'email': 'dra.maria.gonzalez@clinic.com', 'first_name': 'María', 'last_name': 'González', 'specialty': 'Ortodoncista'},
        {'email': 'dr.carlos.ruiz@clinic.com', 'first_name': 'Carlos', 'last_name': 'Ruiz', 'specialty': 'Endodoncista'},
        {'email': 'dra.ana.lopez@clinic.com', 'first_name': 'Ana', 'last_name': 'López', 'specialty': 'Periodoncista'},
        {'email': 'dr.luis.torres@clinic.com', 'first_name': 'Luis', 'last_name': 'Torres', 'specialty': 'Cirujano Oral'},
    ]
    
    created_doctors = []
    for doctor_data in doctors_data:
        doctor_user, created = User.objects.get_or_create(
            email=doctor_data['email'],
            defaults={
                'username': doctor_data['email'].split('@')[0],
                'first_name': doctor_data['first_name'],
                'last_name': doctor_data['last_name'],
                'role': 'doctor',
                'is_staff': True
            }
        )
        if created:
            doctor_user.set_password('doctor123')
            doctor_user.save()
            created_doctors.append(doctor_user)
            print(f"✅ Doctor creado: {doctor_user.get_full_name()} - {doctor_data['specialty']}")
        else:
            created_doctors.append(doctor_user)
    
    # Crear usuarios adicionales para pacientes
    patient_data = [
        {'email': 'maria.garcia@email.com', 'first_name': 'María', 'last_name': 'García'},
        {'email': 'juan.martinez@email.com', 'first_name': 'Juan', 'last_name': 'Martínez'},
        {'email': 'ana.rodriguez@email.com', 'first_name': 'Ana', 'last_name': 'Rodríguez'},
        {'email': 'carlos.lopez@email.com', 'first_name': 'Carlos', 'last_name': 'López'},
        {'email': 'sofia.herrera@email.com', 'first_name': 'Sofía', 'last_name': 'Herrera'},
        {'email': 'diego.morales@email.com', 'first_name': 'Diego', 'last_name': 'Morales'},
        {'email': 'lucia.jimenez@email.com', 'first_name': 'Lucía', 'last_name': 'Jiménez'},
        {'email': 'miguel.castro@email.com', 'first_name': 'Miguel', 'last_name': 'Castro'},
        {'email': 'carmen.vargas@email.com', 'first_name': 'Carmen', 'last_name': 'Vargas'},
        {'email': 'pedro.silva@email.com', 'first_name': 'Pedro', 'last_name': 'Silva'},
    ]
    
    created_patients = []
    for data in patient_data:
        # Crear usuario
        user, user_created = User.objects.get_or_create(
            email=data['email'],
            defaults={
                'username': data['email'].split('@')[0],
                'first_name': data['first_name'],
                'last_name': data['last_name'],
                'role': 'patient',
                'phone': f"+1-555-{random.randint(100, 999)}-{random.randint(1000, 9999)}",
                'birth_date': datetime(1980 + random.randint(0, 30), random.randint(1, 12), random.randint(1, 28)).date()
            }
        )
        
        if user_created:
            user.set_password('paciente123')
            user.save()
            print(f"✅ Usuario creado: {user.email}")
        
        # Crear paciente
        patient, patient_created = Patient.objects.get_or_create(
            user=user,
            defaults={
                'insurance_provider': random.choice(['SeguroDental Plus', 'MediSalud', 'VidaSana', 'DentalCare']),
                'insurance_number': f"POL-{random.randint(100000, 999999)}",
                'medical_history': f"Historial médico básico para {data['first_name']}",
                'allergies': random.choice(['Ninguna', 'Penicilina', 'Latex', 'Anestesia local']),
            }
        )
        
        if patient_created:
            created_patients.append(patient)
            print(f"✅ Paciente creado: {patient.user.get_full_name()}")
    
    # Crear citas para los últimos 3 meses y próximas 2 semanas
    doctors = User.objects.filter(role='doctor')
    appointment_types_qs = AppointmentType.objects.all()
    patients = Patient.objects.all()
    
    if doctors.exists() and appointment_types_qs.exists() and patients.exists():
        # Citas pasadas (últimos 3 meses)
        start_date = timezone.now().date() - timedelta(days=90)
        end_date = timezone.now().date()
        
        current_date = start_date
        appointment_count = 0
        
        while current_date <= end_date:
            # Solo días laborables
            if current_date.weekday() < 5:  # Lunes a Viernes
                # 8-12 citas por día
                daily_appointments = random.randint(8, 12)
                
                for i in range(daily_appointments):
                    hour = random.randint(8, 17)  # 8 AM a 5 PM
                    minute = random.choice([0, 30])  # Cada 30 minutos
                    
                    appointment_time = time(hour, minute)
                    
                    # Evitar duplicados de tiempo para el mismo día
                    existing = Appointment.objects.filter(
                        appointment_date=current_date,
                        start_time=appointment_time
                    ).exists()
                    
                    if not existing:
                        appointment_type = random.choice(appointment_types_qs)
                        start_time = appointment_time
                        # Calcular end_time basado en la duración
                        end_datetime = datetime.combine(current_date, start_time) + timedelta(minutes=appointment_type.duration)
                        end_time = end_datetime.time()
                        
                        appointment = Appointment.objects.create(
                            patient=random.choice(patients),
                            doctor=random.choice(doctors),
                            appointment_type=appointment_type,
                            appointment_date=current_date,
                            start_time=start_time,
                            end_time=end_time,
                            status=random.choice(['confirmed', 'completed', 'cancelled']),
                            patient_notes=f"Cita de {random.choice(['seguimiento', 'consulta', 'tratamiento', 'revisión'])}"
                        )
                        appointment_count += 1
            
            current_date += timedelta(days=1)
        
        # Citas futuras (próximas 2 semanas)
        start_date = timezone.now().date() + timedelta(days=1)
        end_date = start_date + timedelta(days=14)
        
        current_date = start_date
        while current_date <= end_date:
            if current_date.weekday() < 5:  # Días laborables
                daily_appointments = random.randint(6, 10)
                
                for i in range(daily_appointments):
                    hour = random.randint(8, 17)
                    minute = random.choice([0, 30])
                    
                    appointment_time = time(hour, minute)
                    
                    existing = Appointment.objects.filter(
                        appointment_date=current_date,
                        start_time=appointment_time
                    ).exists()
                    
                    if not existing:
                        appointment_type = random.choice(appointment_types_qs)
                        start_time = appointment_time
                        end_datetime = datetime.combine(current_date, start_time) + timedelta(minutes=appointment_type.duration)
                        end_time = end_datetime.time()
                        
                        appointment = Appointment.objects.create(
                            patient=random.choice(patients),
                            doctor=random.choice(doctors),
                            appointment_type=appointment_type,
                            appointment_date=current_date,
                            start_time=start_time,
                            end_time=end_time,
                            status='confirmed',
                            patient_notes=f"Cita programada para {random.choice(['consulta', 'tratamiento', 'revisión'])}"
                        )
                        appointment_count += 1
            
            current_date += timedelta(days=1)
        
        # Citas para hoy
        today = timezone.now().date()
        today_appointments = random.randint(8, 12)
        
        for i in range(today_appointments):
            hour = random.randint(8, 17)
            minute = random.choice([0, 30])
            appointment_time = time(hour, minute)
            
            existing = Appointment.objects.filter(
                appointment_date=today,
                start_time=appointment_time
            ).exists()
            
            if not existing:
                appointment_type = random.choice(appointment_types_qs)
                start_time = appointment_time
                end_datetime = datetime.combine(today, start_time) + timedelta(minutes=appointment_type.duration)
                end_time = end_datetime.time()
                
                appointment = Appointment.objects.create(
                    patient=random.choice(patients),
                    doctor=random.choice(doctors),
                    appointment_type=appointment_type,
                    appointment_date=today,
                    start_time=start_time,
                    end_time=end_time,
                    status=random.choice(['confirmed', 'in_progress', 'completed']),
                    patient_notes=f"Cita de hoy - {random.choice(['consulta general', 'seguimiento', 'urgencia'])}"
                )
                appointment_count += 1
        
        print(f"✅ {appointment_count} citas creadas")
    
    # Mostrar estadísticas finales
    print("\n📊 Estadísticas finales:")
    print(f"   - Usuarios totales: {User.objects.count()}")
    print(f"   - Pacientes totales: {Patient.objects.count()}")
    print(f"   - Doctores totales: {User.objects.filter(role='doctor').count()}")
    print(f"   - Tipos de citas: {AppointmentType.objects.count()}")
    print(f"   - Citas totales: {Appointment.objects.count()}")
    print(f"   - Citas de hoy: {Appointment.objects.filter(appointment_date=timezone.now().date()).count()}")
    print(f"   - Citas este mes: {Appointment.objects.filter(appointment_date__gte=timezone.now().date().replace(day=1)).count()}")

if __name__ == '__main__':
    create_comprehensive_sample_data()
    print("\n🎉 ¡Datos de ejemplo completos creados exitosamente!")