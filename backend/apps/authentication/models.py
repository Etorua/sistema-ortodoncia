"""
Modelos de autenticación y usuarios
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import RegexValidator
from apps.core.models import BaseModel, Address, ContactInfo


# Validador personalizado para nombres de usuario más flexible
username_validator = RegexValidator(
    regex=r'^[\w.@+\-\s]+$',
    message=_('Introduzca un nombre de usuario válido. Este valor puede contener letras, números, espacios y los caracteres @/./+/-/_'),
    flags=0
)


class User(AbstractUser, BaseModel, Address, ContactInfo):
    """
    Usuario personalizado para el sistema de ortodoncia
    """
    
    ROLE_CHOICES = [
        ('admin', _('Administrador')),
        ('doctor', _('Doctor')),
        ('receptionist', _('Recepcionista')),
        ('contador', _('Contador')),
        ('patient', _('Paciente')),
    ]
    
    GENDER_CHOICES = [
        ('M', _('Masculino')),
        ('F', _('Femenino')),
        ('O', _('Otro')),
    ]
    
    # Información personal
    role = models.CharField(
        _('Rol'),
        max_length=20,
        choices=ROLE_CHOICES,
        default='patient',
        help_text=_('Rol del usuario en el sistema')
    )
    
    profile_picture = models.ImageField(
        _('Foto de perfil'),
        upload_to='profiles/',
        blank=True,
        null=True,
        help_text=_('Foto de perfil del usuario')
    )
    
    birth_date = models.DateField(
        _('Fecha de nacimiento'),
        blank=True,
        null=True,
        help_text=_('Fecha de nacimiento')
    )
    
    gender = models.CharField(
        _('Género'),
        max_length=1,
        choices=GENDER_CHOICES,
        blank=True,
        help_text=_('Género del usuario')
    )
    
    # Información profesional (para doctores y personal)
    professional_license = models.CharField(
        _('Cédula profesional'),
        max_length=50,
        blank=True,
        help_text=_('Número de cédula profesional')
    )
    
    specialties = models.ManyToManyField(
        'Specialty',
        verbose_name=_('Especialidades'),
        blank=True,
        help_text=_('Especialidades médicas del doctor')
    )
    
    # Configuraciones
    receive_notifications = models.BooleanField(
        _('Recibir notificaciones'),
        default=True,
        help_text=_('Recibir notificaciones por email y SMS')
    )
    
    language = models.CharField(
        _('Idioma'),
        max_length=10,
        default='es',
        help_text=_('Idioma preferido del usuario')
    )
    
    timezone = models.CharField(
        _('Zona horaria'),
        max_length=50,
        default='America/Mexico_City',
        help_text=_('Zona horaria del usuario')
    )
    
    # Sobrescribir el campo username para usar nuestro validador personalizado
    username = models.CharField(
        _('Nombre de usuario'),
        max_length=150,
        unique=True,
        validators=[username_validator],
        help_text=_('Requerido. 150 caracteres o menos. Letras, números, espacios y @/./+/-/_ únicamente.'),
        error_messages={
            'unique': _("Un usuario con ese nombre ya existe."),
        },
    )
    
    class Meta:
        verbose_name = _('Usuario')
        verbose_name_plural = _('Usuarios')
        db_table = 'auth_user'
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.get_role_display()})"
    
    @property
    def is_doctor(self):
        return self.role == 'doctor'
    
    @property
    def is_patient(self):
        return self.role == 'patient'
    
    @property
    def is_admin(self):
        return self.role == 'admin'
    
    @property
    def is_receptionist(self):
        return self.role == 'receptionist'
    
    def get_full_name(self):
        """Retorna el nombre completo del usuario"""
        return f"{self.first_name} {self.last_name}".strip()
    
    def can_access_patient_data(self, patient):
        """Verifica si el usuario puede acceder a los datos de un paciente"""
        if self.is_admin or self.is_doctor:
            return True
        if self.is_patient and self == patient:
            return True
        return False


class Specialty(BaseModel):
    """
    Especialidades médicas
    """
    name = models.CharField(
        _('Nombre'),
        max_length=100,
        unique=True,
        help_text=_('Nombre de la especialidad')
    )
    
    description = models.TextField(
        _('Descripción'),
        blank=True,
        help_text=_('Descripción de la especialidad')
    )
    
    color = models.CharField(
        _('Color'),
        max_length=7,
        default='#007bff',
        help_text=_('Color hex para identificar la especialidad')
    )
    
    class Meta:
        verbose_name = _('Especialidad')
        verbose_name_plural = _('Especialidades')
        ordering = ['name']
    
    def __str__(self):
        return self.name


class DoctorSchedule(BaseModel):
    """
    Horarios de trabajo de los doctores
    """
    
    WEEKDAY_CHOICES = [
        (0, _('Lunes')),
        (1, _('Martes')),
        (2, _('Miércoles')),
        (3, _('Jueves')),
        (4, _('Viernes')),
        (5, _('Sábado')),
        (6, _('Domingo')),
    ]
    
    doctor = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='schedules',
        verbose_name=_('Doctor'),
        help_text=_('Doctor al que pertenece el horario')
    )
    
    weekday = models.IntegerField(
        _('Día de la semana'),
        choices=WEEKDAY_CHOICES,
        help_text=_('Día de la semana (0=Lunes, 6=Domingo)')
    )
    
    start_time = models.TimeField(
        _('Hora de inicio'),
        help_text=_('Hora de inicio del turno')
    )
    
    end_time = models.TimeField(
        _('Hora de fin'),
        help_text=_('Hora de fin del turno')
    )
    
    appointment_duration = models.IntegerField(
        _('Duración de cita'),
        default=30,
        help_text=_('Duración en minutos de cada cita')
    )
    
    class Meta:
        verbose_name = _('Horario de doctor')
        verbose_name_plural = _('Horarios de doctores')
        unique_together = ['doctor', 'weekday', 'start_time']
        ordering = ['weekday', 'start_time']
    
    def __str__(self):
        return f"{self.doctor.get_full_name()} - {self.get_weekday_display()} {self.start_time}-{self.end_time}"