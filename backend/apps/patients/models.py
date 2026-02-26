"""
Modelos de pacientes
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel
from apps.authentication.models import User


class Patient(BaseModel):
    """
    Información adicional específica de pacientes
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='patient_profile',
        verbose_name=_('Usuario'),
        help_text=_('Usuario asociado al paciente')
    )
    
    # Información médica general
    medical_history = models.TextField(
        _('Historial médico'),
        blank=True,
        help_text=_('Historial médico general del paciente')
    )
    
    allergies = models.TextField(
        _('Alergias'),
        blank=True,
        help_text=_('Alergias conocidas del paciente')
    )
    
    current_medications = models.TextField(
        _('Medicamentos actuales'),
        blank=True,
        help_text=_('Medicamentos que está tomando actualmente')
    )
    
    # Información de referencia
    referred_by = models.CharField(
        _('Referido por'),
        max_length=200,
        blank=True,
        help_text=_('Quién refirió al paciente')
    )
    
    # Información de seguro
    insurance_provider = models.CharField(
        _('Aseguradora'),
        max_length=200,
        blank=True,
        help_text=_('Compañía de seguros')
    )
    
    insurance_number = models.CharField(
        _('Número de póliza'),
        max_length=100,
        blank=True,
        help_text=_('Número de póliza de seguro')
    )
    
    # Notas generales
    notes = models.TextField(
        _('Notas'),
        blank=True,
        help_text=_('Notas adicionales sobre el paciente')
    )
    
    class Meta:
        verbose_name = _('Paciente')
        verbose_name_plural = _('Pacientes')
        ordering = ['user__last_name', 'user__first_name']
    
    def __str__(self):
        return f"{self.user.get_full_name()}"
    
    @property
    def full_name(self):
        return self.user.get_full_name()
    
    @property
    def age(self):
        if self.user.birth_date:
            from datetime import date
            today = date.today()
            return today.year - self.user.birth_date.year - (
                (today.month, today.day) < (self.user.birth_date.month, self.user.birth_date.day)
            )
        return None