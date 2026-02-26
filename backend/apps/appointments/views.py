"""
Vistas para la aplicación de citas
"""
from rest_framework import viewsets, permissions, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.db.models import Q
from datetime import datetime, timedelta, date
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
# Vista para agenda diaria del doctor
@login_required
def doctor_agenda_view(request):
    if not hasattr(request.user, 'role') or request.user.role != 'doctor':
        return render(request, '403.html', status=403)
    today = date.today()
    citas = Appointment.objects.filter(doctor=request.user, appointment_date=today).select_related('patient')
    return render(request, 'appointments/doctor_agenda.html', {'citas': citas})
import calendar

from .models import Appointment, AppointmentType, Room, AppointmentReminder
from .serializers import (
    AppointmentSerializer, AppointmentListSerializer, AppointmentCalendarSerializer,
    AppointmentTypeSerializer, RoomSerializer, AppointmentReminderSerializer
)
from apps.core.permissions import IsReceptionistOrAbove, IsDoctorOrAdmin


class AppointmentTypeViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestionar tipos de citas
    """
    queryset = AppointmentType.objects.all()
    serializer_class = AppointmentTypeSerializer
    permission_classes = [permissions.IsAuthenticated, IsReceptionistOrAbove]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_active']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'duration', 'created_at']
    ordering = ['name']


class RoomViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestionar salas
    """
    queryset = Room.objects.all()
    serializer_class = RoomSerializer
    permission_classes = [permissions.IsAuthenticated, IsReceptionistOrAbove]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_active']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'capacity', 'created_at']
    ordering = ['name']


class AppointmentViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestionar citas
    """
    queryset = Appointment.objects.select_related(
        'patient__user', 'doctor', 'appointment_type', 'room', 'created_by'
    ).all()
    serializer_class = AppointmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'priority', 'doctor', 'appointment_type', 'room']
    search_fields = ['patient__user__first_name', 'patient__user__last_name', 'title', 'description']
    ordering_fields = ['appointment_date', 'start_time', 'created_at']
    ordering = ['appointment_date', 'start_time']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return AppointmentListSerializer
        elif self.action == 'calendar':
            return AppointmentCalendarSerializer
        return AppointmentSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # Filtrar según el rol del usuario
        if user.role == 'patient':
            # Los pacientes solo ven sus propias citas
            return queryset.filter(patient__user=user)
        elif user.role == 'doctor':
            # Los doctores ven sus citas y pueden ver otras (solo lectura)
            return queryset.filter(
                Q(doctor=user) | Q(status__in=['scheduled', 'confirmed'])
            )
        elif user.role in ['receptionist', 'admin']:
            # Recepcionistas y admins ven todas las citas
            return queryset
        
        return queryset.none()
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    @action(detail=False, methods=['get'])
    def calendar(self, request):
        """
        Endpoint optimizado para vista de calendario
        """
        start_date = request.query_params.get('start')
        end_date = request.query_params.get('end')
        doctor_id = request.query_params.get('doctor')
        
        queryset = self.get_queryset()
        
        # Filtrar por rango de fechas
        if start_date:
            queryset = queryset.filter(appointment_date__gte=start_date)
        if end_date:
            queryset = queryset.filter(appointment_date__lte=end_date)
        if doctor_id:
            queryset = queryset.filter(doctor_id=doctor_id)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def today(self, request):
        """
        Obtiene las citas de hoy
        """
        today = date.today()
        queryset = self.get_queryset().filter(appointment_date=today)
        serializer = AppointmentListSerializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        """
        Obtiene las próximas citas (próximos 7 días)
        """
        today = date.today()
        week_later = today + timedelta(days=7)
        queryset = self.get_queryset().filter(
            appointment_date__range=[today, week_later],
            status__in=['scheduled', 'confirmed']
        )
        serializer = AppointmentListSerializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def confirm(self, request, pk=None):
        """
        Confirma una cita
        """
        appointment = self.get_object()
        
        if appointment.status != 'scheduled':
            return Response(
                {'error': 'Solo se pueden confirmar citas programadas'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        appointment.status = 'confirmed'
        appointment.save()
        
        serializer = self.get_serializer(appointment)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """
        Cancela una cita
        """
        appointment = self.get_object()
        
        if not appointment.can_be_cancelled():
            return Response(
                {'error': 'Esta cita no puede ser cancelada'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        cancellation_reason = request.data.get('reason', '')
        
        appointment.status = 'cancelled'
        appointment.cancelled_by = request.user
        appointment.cancelled_at = timezone.now()
        appointment.cancellation_reason = cancellation_reason
        appointment.save()
        
        serializer = self.get_serializer(appointment)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        """
        Inicia una cita (marca como en progreso)
        """
        appointment = self.get_object()
        
        if appointment.status not in ['scheduled', 'confirmed']:
            return Response(
                {'error': 'Solo se pueden iniciar citas programadas o confirmadas'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        appointment.status = 'in_progress'
        appointment.save()
        
        serializer = self.get_serializer(appointment)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """
        Completa una cita
        """
        appointment = self.get_object()
        
        if appointment.status != 'in_progress':
            return Response(
                {'error': 'Solo se pueden completar citas en progreso'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Actualizar notas del doctor si se proporcionan
        doctor_notes = request.data.get('doctor_notes')
        if doctor_notes:
            appointment.doctor_notes = doctor_notes
        
        appointment.status = 'completed'
        appointment.save()
        
        serializer = self.get_serializer(appointment)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def availability(self, request):
        """
        Verifica disponibilidad de horarios
        """
        doctor_id = request.query_params.get('doctor')
        date_str = request.query_params.get('date')
        
        if not doctor_id or not date_str:
            return Response(
                {'error': 'Se requieren parámetros doctor y date'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            appointment_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {'error': 'Formato de fecha inválido. Use YYYY-MM-DD'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Obtener citas existentes del doctor para esa fecha
        existing_appointments = Appointment.objects.filter(
            doctor_id=doctor_id,
            appointment_date=appointment_date,
            status__in=['scheduled', 'confirmed', 'in_progress']
        ).values('start_time', 'end_time')
        
        # Obtener horario del doctor para ese día de la semana
        weekday = appointment_date.weekday()  # 0=Monday, 6=Sunday
        
        from apps.authentication.models import DoctorSchedule
        doctor_schedules = DoctorSchedule.objects.filter(
            doctor_id=doctor_id,
            weekday=weekday
        )
        
        availability = []
        for schedule in doctor_schedules:
            # Generar slots disponibles basados en la duración de cita estándar
            duration_minutes = schedule.appointment_duration
            current_time = schedule.start_time
            
            while current_time < schedule.end_time:
                next_time = (
                    datetime.combine(appointment_date, current_time) + 
                    timedelta(minutes=duration_minutes)
                ).time()
                
                if next_time <= schedule.end_time:
                    # Verificar si el slot está disponible
                    is_available = not any(
                        apt['start_time'] <= current_time < apt['end_time'] or
                        current_time < apt['start_time'] < next_time
                        for apt in existing_appointments
                    )
                    
                    if is_available:
                        availability.append({
                            'start_time': current_time.strftime('%H:%M'),
                            'end_time': next_time.strftime('%H:%M'),
                            'available': True
                        })
                
                current_time = next_time
        
        return Response({'date': date_str, 'slots': availability})


class AppointmentReminderViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestionar recordatorios de citas
    """
    queryset = AppointmentReminder.objects.select_related('appointment__patient__user').all()
    serializer_class = AppointmentReminderSerializer
    permission_classes = [permissions.IsAuthenticated, IsReceptionistOrAbove]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['reminder_type', 'status']
    ordering_fields = ['scheduled_for', 'sent_at', 'created_at']
    ordering = ['scheduled_for']
    
    @action(detail=False, methods=['get'])
    def pending(self, request):
        """
        Obtiene recordatorios pendientes de envío
        """
        now = timezone.now()
        pending_reminders = self.get_queryset().filter(
            status='pending',
            scheduled_for__lte=now
        )
        serializer = self.get_serializer(pending_reminders, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def send(self, request, pk=None):
        """
        Envía un recordatorio manualmente
        """
        reminder = self.get_object()
        
        if reminder.status != 'pending':
            return Response(
                {'error': 'Solo se pueden enviar recordatorios pendientes'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Aquí iría la lógica de envío (email, SMS, WhatsApp)
        # Por ahora solo actualizamos el estado
        reminder.status = 'sent'
        reminder.sent_at = timezone.now()
        reminder.save()
        
        serializer = self.get_serializer(reminder)
        return Response(serializer.data)