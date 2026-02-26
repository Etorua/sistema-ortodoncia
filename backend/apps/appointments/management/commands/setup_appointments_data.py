"""
Fixture para crear datos iniciales del sistema de citas
"""
from django.core.management.base import BaseCommand
from apps.appointments.models import AppointmentType, Room


class Command(BaseCommand):
    help = 'Crear datos iniciales para el sistema de citas'
    
    def handle(self, *args, **options):
        # Crear tipos de citas
        appointment_types = [
            {
                'name': 'Consulta Inicial',
                'description': 'Primera consulta para evaluación ortodóntica',
                'duration': 60,
                'color': '#007bff',
                'requires_preparation': True
            },
            {
                'name': 'Control Mensual',
                'description': 'Revisión mensual de aparatos ortodónticos',
                'duration': 30,
                'color': '#28a745',
                'requires_preparation': False
            },
            {
                'name': 'Colocación de Brackets',
                'description': 'Instalación de aparatos fijos',
                'duration': 90,
                'color': '#fd7e14',
                'requires_preparation': True
            },
            {
                'name': 'Retiro de Aparatos',
                'description': 'Remoción de brackets y limpieza',
                'duration': 60,
                'color': '#6f42c1',
                'requires_preparation': True
            },
            {
                'name': 'Emergencia',
                'description': 'Consulta de emergencia',
                'duration': 30,
                'color': '#dc3545',
                'requires_preparation': False
            },
            {
                'name': 'Toma de Radiografías',
                'description': 'Estudios radiográficos',
                'duration': 20,
                'color': '#17a2b8',
                'requires_preparation': False
            }
        ]
        
        for apt_type_data in appointment_types:
            apt_type, created = AppointmentType.objects.get_or_create(
                name=apt_type_data['name'],
                defaults=apt_type_data
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'Tipo de cita creado: {apt_type.name}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'Tipo de cita ya existe: {apt_type.name}')
                )
        
        # Crear salas
        rooms = [
            {
                'name': 'Consultorio 1',
                'description': 'Consultorio principal con sillón dental completo',
                'capacity': 3,
                'equipment': [
                    'Sillón dental', 'Lámpara de alta intensidad', 
                    'Aspirador dental', 'Compresor de aire',
                    'Equipo de rayos X intraoral'
                ]
            },
            {
                'name': 'Consultorio 2',
                'description': 'Consultorio secundario para procedimientos menores',
                'capacity': 2,
                'equipment': [
                    'Sillón dental', 'Lámpara LED', 
                    'Aspirador portátil', 'Instrumental básico'
                ]
            },
            {
                'name': 'Sala de Rayos X',
                'description': 'Sala especializada para estudios radiográficos',
                'capacity': 2,
                'equipment': [
                    'Equipo de rayos X panorámico',
                    'Equipo de rayos X lateral',
                    'Procesador digital de imágenes',
                    'Protección plomada'
                ]
            },
            {
                'name': 'Sala de Espera',
                'description': 'Área de espera para pacientes',
                'capacity': 10,
                'equipment': [
                    'Asientos cómodos', 'Mesa de revistas',
                    'Sistema de entretenimiento', 'Wi-Fi gratuito'
                ]
            }
        ]
        
        for room_data in rooms:
            room, created = Room.objects.get_or_create(
                name=room_data['name'],
                defaults=room_data
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'Sala creada: {room.name}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'Sala ya existe: {room.name}')
                )
        
        self.stdout.write(
            self.style.SUCCESS('Datos iniciales creados exitosamente')
        )