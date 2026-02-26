"""
Serializadores para la aplicación de citas
"""
from rest_framework import serializers
from .models import Appointment, AppointmentType, Room, AppointmentReminder
from apps.patients.serializers import PatientListSerializer
from apps.authentication.serializers import UserSerializer


class AppointmentTypeSerializer(serializers.ModelSerializer):
    """
    Serializador para tipos de citas
    """
    class Meta:
        model = AppointmentType
        fields = [
            'id', 'name', 'description', 'duration', 'color', 
            'requires_preparation', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class RoomSerializer(serializers.ModelSerializer):
    """
    Serializador para salas
    """
    class Meta:
        model = Room
        fields = [
            'id', 'name', 'description', 'capacity', 'equipment', 
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class AppointmentSerializer(serializers.ModelSerializer):
    """
    Serializador completo para citas
    """
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    doctor_name = serializers.CharField(source='doctor.get_full_name', read_only=True)
    appointment_type_name = serializers.CharField(source='appointment_type.name', read_only=True)
    room_name = serializers.CharField(source='room.name', read_only=True)
    duration_minutes = serializers.IntegerField(read_only=True)
    is_today = serializers.BooleanField(read_only=True)
    is_upcoming = serializers.BooleanField(read_only=True)
    
    # Campos anidados opcionales
    patient_details = PatientListSerializer(source='patient', read_only=True)
    doctor_details = UserSerializer(source='doctor', read_only=True)
    appointment_type_details = AppointmentTypeSerializer(source='appointment_type', read_only=True)
    room_details = RoomSerializer(source='room', read_only=True)
    
    class Meta:
        model = Appointment
        fields = [
            'id', 'patient', 'doctor', 'appointment_type', 'room',
            'title', 'description', 'appointment_date', 'start_time', 'end_time',
            'status', 'priority', 'send_reminder', 'reminder_sent', 'reminder_sent_at',
            'patient_notes', 'doctor_notes', 'created_by', 'cancelled_by', 
            'cancelled_at', 'cancellation_reason', 'is_active', 'created_at', 'updated_at',
            # Campos calculados
            'patient_name', 'doctor_name', 'appointment_type_name', 'room_name',
            'duration_minutes', 'is_today', 'is_upcoming',
            # Campos anidados
            'patient_details', 'doctor_details', 'appointment_type_details', 'room_details'
        ]
        read_only_fields = [
            'id', 'reminder_sent', 'reminder_sent_at', 'cancelled_by', 
            'cancelled_at', 'created_at', 'updated_at'
        ]
    
    def validate(self, data):
        """Validaciones personalizadas"""
        # Validar disponibilidad del doctor
        appointment_date = data.get('appointment_date')
        start_time = data.get('start_time')
        end_time = data.get('end_time')
        doctor = data.get('doctor')
        room = data.get('room')
        
        if appointment_date and start_time and end_time and doctor:
            # Verificar conflictos de horario del doctor
            conflicting_appointments = Appointment.objects.filter(
                doctor=doctor,
                appointment_date=appointment_date,
                status__in=['scheduled', 'confirmed', 'in_progress']
            ).filter(
                models.Q(start_time__lt=end_time) & models.Q(end_time__gt=start_time)
            )
            
            # Excluir la cita actual si estamos editando
            if self.instance:
                conflicting_appointments = conflicting_appointments.exclude(id=self.instance.id)
            
            if conflicting_appointments.exists():
                raise serializers.ValidationError(
                    f"El doctor {doctor.get_full_name()} ya tiene una cita programada en ese horario."
                )
        
        # Validar disponibilidad de la sala
        if room and appointment_date and start_time and end_time:
            conflicting_room_appointments = Appointment.objects.filter(
                room=room,
                appointment_date=appointment_date,
                status__in=['scheduled', 'confirmed', 'in_progress']
            ).filter(
                models.Q(start_time__lt=end_time) & models.Q(end_time__gt=start_time)
            )
            
            if self.instance:
                conflicting_room_appointments = conflicting_room_appointments.exclude(id=self.instance.id)
            
            if conflicting_room_appointments.exists():
                raise serializers.ValidationError(
                    f"La sala {room.name} ya está ocupada en ese horario."
                )
        
        return data


class AppointmentListSerializer(serializers.ModelSerializer):
    """
    Serializador simplificado para listado de citas
    """
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    doctor_name = serializers.CharField(source='doctor.get_full_name', read_only=True)
    appointment_type_name = serializers.CharField(source='appointment_type.name', read_only=True)
    appointment_type_color = serializers.CharField(source='appointment_type.color', read_only=True)
    room_name = serializers.CharField(source='room.name', read_only=True)
    duration_minutes = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Appointment
        fields = [
            'id', 'patient_name', 'doctor_name', 'appointment_type_name', 
            'appointment_type_color', 'room_name', 'title', 'appointment_date', 
            'start_time', 'end_time', 'status', 'priority', 'duration_minutes'
        ]


class AppointmentCalendarSerializer(serializers.ModelSerializer):
    """
    Serializador optimizado para vista de calendario
    """
    title = serializers.SerializerMethodField()
    start = serializers.SerializerMethodField()
    end = serializers.SerializerMethodField()
    color = serializers.CharField(source='appointment_type.color', read_only=True)
    
    class Meta:
        model = Appointment
        fields = [
            'id', 'title', 'start', 'end', 'color', 'status', 'priority'
        ]
    
    def get_title(self, obj):
        return f"{obj.patient.full_name} - {obj.appointment_type.name}"
    
    def get_start(self, obj):
        return f"{obj.appointment_date}T{obj.start_time}"
    
    def get_end(self, obj):
        return f"{obj.appointment_date}T{obj.end_time}"


class AppointmentReminderSerializer(serializers.ModelSerializer):
    """
    Serializador para recordatorios de citas
    """
    appointment_title = serializers.CharField(source='appointment.title', read_only=True)
    patient_name = serializers.CharField(source='appointment.patient.full_name', read_only=True)
    
    class Meta:
        model = AppointmentReminder
        fields = [
            'id', 'appointment', 'reminder_type', 'scheduled_for', 'sent_at',
            'status', 'message', 'error_message', 'appointment_title', 'patient_name',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'sent_at', 'created_at', 'updated_at']