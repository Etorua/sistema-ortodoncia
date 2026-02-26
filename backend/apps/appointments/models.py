"""
Modelos para gestión de citas
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.exceptions import ValidationError
from apps.core.models import BaseModel
from apps.authentication.models import User
from apps.patients.models import Patient
import datetime


class AppointmentType(BaseModel):
    """
    Tipos de citas (consulta, limpieza, tratamiento, etc.)
    """
    name = models.CharField(
        _('Nombre'),
        max_length=100,
        unique=True,
        help_text=_('Nombre del tipo de cita')
    )
    
    description = models.TextField(
        _('Descripción'),
        blank=True,
        help_text=_('Descripción del tipo de cita')
    )
    
    duration = models.IntegerField(
        _('Duración (minutos)'),
        default=30,
        help_text=_('Duración estimada en minutos')
    )
    
    color = models.CharField(
        _('Color'),
        max_length=7,
        default='#2196f3',
        help_text=_('Color hex para el calendario')
    )
    
    requires_preparation = models.BooleanField(
        _('Requiere preparación'),
        default=False,
        help_text=_('Si requiere preparación previa del paciente')
    )
    
    class Meta:
        verbose_name = _('Tipo de cita')
        verbose_name_plural = _('Tipos de citas')
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Room(BaseModel):
    """
    Salas o consultorios disponibles
    """
    name = models.CharField(
        _('Nombre'),
        max_length=100,
        unique=True,
        help_text=_('Nombre de la sala')
    )
    
    description = models.TextField(
        _('Descripción'),
        blank=True,
        help_text=_('Descripción de la sala')
    )
    
    capacity = models.IntegerField(
        _('Capacidad'),
        default=1,
        help_text=_('Número máximo de personas')
    )
    
    equipment = models.TextField(
        _('Equipamiento'),
        blank=True,
        help_text=_('Lista de equipamiento disponible')
    )
    
    class Meta:
        verbose_name = _('Sala')
        verbose_name_plural = _('Salas')
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Appointment(BaseModel):
    """
    Cita médica
    """
    
    STATUS_CHOICES = [
        ('scheduled', _('Programada')),
        ('confirmed', _('Confirmada')),
        ('in_progress', _('En progreso')),
        ('completed', _('Completada')),
        ('cancelled', _('Cancelada')),
        ('no_show', _('No se presentó')),
    ]
    
    PRIORITY_CHOICES = [
        ('low', _('Baja')),
        ('normal', _('Normal')),
        ('high', _('Alta')),
        ('urgent', _('Urgente')),
    ]
    
    # Relaciones principales
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='appointments',
        verbose_name=_('Paciente'),
        help_text=_('Paciente de la cita')
    )
    
    doctor = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='doctor_appointments',
        verbose_name=_('Doctor'),
        help_text=_('Doctor asignado a la cita'),
        limit_choices_to={'role': 'doctor'}
    )
    
    appointment_type = models.ForeignKey(
        AppointmentType,
        on_delete=models.CASCADE,
        related_name='appointments',
        verbose_name=_('Tipo de cita'),
        help_text=_('Tipo de cita médica')
    )
    
    room = models.ForeignKey(
        Room,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='appointments',
        verbose_name=_('Sala'),
        help_text=_('Sala asignada para la cita')
    )
    
    # Información básica
    title = models.CharField(
        _('Título'),
        max_length=200,
        help_text=_('Título descriptivo de la cita')
    )
    
    description = models.TextField(
        _('Descripción'),
        blank=True,
        help_text=_('Descripción detallada de la cita')
    )
    
    # Fecha y hora
    appointment_date = models.DateField(
        _('Fecha de la cita'),
        help_text=_('Fecha programada para la cita')
    )
    
    start_time = models.TimeField(
        _('Hora de inicio'),
        help_text=_('Hora de inicio de la cita')
    )
    
    end_time = models.TimeField(
        _('Hora de fin'),
        help_text=_('Hora de finalización de la cita')
    )
    
    # Estado y prioridad
    status = models.CharField(
        _('Estado'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='scheduled',
        help_text=_('Estado actual de la cita')
    )
    
    priority = models.CharField(
        _('Prioridad'),
        max_length=20,
        choices=PRIORITY_CHOICES,
        default='normal',
        help_text=_('Nivel de prioridad de la cita')
    )
    
    # Configuraciones de recordatorios
    send_reminder = models.BooleanField(
        _('Enviar recordatorio'),
        default=True,
        help_text=_('Si se debe enviar recordatorio al paciente')
    )
    
    reminder_sent = models.BooleanField(
        _('Recordatorio enviado'),
        default=False,
        help_text=_('Si ya se envió el recordatorio')
    )
    
    reminder_sent_at = models.DateTimeField(
        _('Recordatorio enviado en'),
        null=True,
        blank=True,
        help_text=_('Fecha y hora del envío del recordatorio')
    )
    
    # Notas adicionales
    patient_notes = models.TextField(
        _('Notas del paciente'),
        blank=True,
        help_text=_('Notas proporcionadas por el paciente')
    )
    
    doctor_notes = models.TextField(
        _('Notas del doctor'),
        blank=True,
        help_text=_('Notas del doctor sobre la cita')
    )
    
    # Información de control
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_appointments',
        verbose_name=_('Creado por'),
        help_text=_('Usuario que creó la cita')
    )
    
    cancelled_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='cancelled_appointments',
        verbose_name=_('Cancelado por'),
        help_text=_('Usuario que canceló la cita')
    )
    
    cancelled_at = models.DateTimeField(
        _('Cancelado en'),
        null=True,
        blank=True,
        help_text=_('Fecha y hora de cancelación')
    )
    
    cancellation_reason = models.TextField(
        _('Motivo de cancelación'),
        blank=True,
        help_text=_('Razón por la cual se canceló la cita')
    )
    
    class Meta:
        verbose_name = _('Cita')
        verbose_name_plural = _('Citas')
        ordering = ['appointment_date', 'start_time']
        indexes = [
            models.Index(fields=['appointment_date', 'status']),
            models.Index(fields=['doctor', 'appointment_date']),
            models.Index(fields=['patient', 'appointment_date']),
        ]
    
    def __str__(self):
        return f"{self.patient.full_name} - {self.appointment_date} {self.start_time}"
    
    def clean(self):
        """Validaciones personalizadas"""
        super().clean()
        
        # Validar que la fecha no sea en el pasado
        if self.appointment_date < datetime.date.today():
            raise ValidationError(_('No se pueden programar citas en fechas pasadas'))
        
        # Validar que la hora de inicio sea antes que la de fin
        if self.start_time >= self.end_time:
            raise ValidationError(_('La hora de inicio debe ser anterior a la hora de fin'))
    
    @property
    def duration_minutes(self):
        """Calcula la duración de la cita en minutos"""
        if self.start_time and self.end_time:
            start_dt = datetime.datetime.combine(datetime.date.today(), self.start_time)
            end_dt = datetime.datetime.combine(datetime.date.today(), self.end_time)
            return int((end_dt - start_dt).total_seconds() / 60)
        return 0
    
    @property
    def is_today(self):
        """Verifica si la cita es hoy"""
        return self.appointment_date == datetime.date.today()
    
    @property
    def is_upcoming(self):
        """Verifica si la cita es futura"""
        return self.appointment_date > datetime.date.today()
    
    def can_be_cancelled(self):
        """Verifica si la cita puede ser cancelada"""
        return self.status in ['scheduled', 'confirmed']
    
    def can_be_rescheduled(self):
        """Verifica si la cita puede ser reprogramada"""
        return self.status in ['scheduled', 'confirmed']


class AppointmentReminder(BaseModel):
    """
    Recordatorios de citas
    """
    
    REMINDER_TYPE_CHOICES = [
        ('email', _('Correo electrónico')),
        ('sms', _('SMS')),
        ('whatsapp', _('WhatsApp')),
        ('call', _('Llamada telefónica')),
    ]
    
    STATUS_CHOICES = [
        ('pending', _('Pendiente')),
        ('sent', _('Enviado')),
        ('delivered', _('Entregado')),
        ('failed', _('Falló')),
    ]
    
    appointment = models.ForeignKey(
        Appointment,
        on_delete=models.CASCADE,
        related_name='reminders',
        verbose_name=_('Cita'),
        help_text=_('Cita asociada al recordatorio')
    )
    
    reminder_type = models.CharField(
        _('Tipo de recordatorio'),
        max_length=20,
        choices=REMINDER_TYPE_CHOICES,
        help_text=_('Método de envío del recordatorio')
    )
    
    scheduled_for = models.DateTimeField(
        _('Programado para'),
        help_text=_('Fecha y hora programada para enviar el recordatorio')
    )
    
    sent_at = models.DateTimeField(
        _('Enviado en'),
        null=True,
        blank=True,
        help_text=_('Fecha y hora real de envío')
    )
    
    status = models.CharField(
        _('Estado'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        help_text=_('Estado del recordatorio')
    )
    
    message = models.TextField(
        _('Mensaje'),
        help_text=_('Contenido del mensaje de recordatorio')
    )
    
    error_message = models.TextField(
        _('Mensaje de error'),
        blank=True,
        help_text=_('Detalles del error si falló el envío')
    )
    
    class Meta:
        verbose_name = _('Recordatorio de cita')
        verbose_name_plural = _('Recordatorios de citas')
        ordering = ['scheduled_for']
    
    def __str__(self):
        return f"Recordatorio {self.get_reminder_type_display()} - {self.appointment}"