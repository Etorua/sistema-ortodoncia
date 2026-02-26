"""
Modelos base y utilidades compartidas
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
import uuid


class TimestampedModel(models.Model):
    """
    Modelo abstracto que añade campos de timestamp
    """
    created_at = models.DateTimeField(
        _('Fecha de creación'),
        auto_now_add=True,
        help_text=_('Fecha y hora de creación del registro')
    )
    updated_at = models.DateTimeField(
        _('Última actualización'),
        auto_now=True,
        help_text=_('Fecha y hora de la última actualización')
    )
    
    class Meta:
        abstract = True


class UUIDModel(models.Model):
    """
    Modelo abstracto que añade campo UUID
    """
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text=_('Identificador único del registro')
    )
    
    class Meta:
        abstract = True


class BaseModel(TimestampedModel, UUIDModel):
    """
    Modelo base que combina timestamp y UUID
    """
    is_active = models.BooleanField(
        _('Activo'),
        default=True,
        help_text=_('Indica si el registro está activo')
    )
    
    class Meta:
        abstract = True


class Address(models.Model):
    """
    Modelo para direcciones
    """
    street = models.CharField(
        _('Calle'),
        max_length=200,
        blank=True,
        help_text=_('Nombre de la calle y número')
    )
    neighborhood = models.CharField(
        _('Colonia'),
        max_length=100,
        blank=True,
        help_text=_('Colonia o barrio')
    )
    city = models.CharField(
        _('Ciudad'),
        max_length=100,
        blank=True,
        help_text=_('Ciudad')
    )
    state = models.CharField(
        _('Estado'),
        max_length=100,
        blank=True,
        help_text=_('Estado o provincia')
    )
    postal_code = models.CharField(
        _('Código postal'),
        max_length=10,
        blank=True,
        help_text=_('Código postal')
    )
    country = models.CharField(
        _('País'),
        max_length=100,
        default='México',
        blank=True,
        help_text=_('País')
    )
    
    class Meta:
        abstract = True
        verbose_name = _('Dirección')
        verbose_name_plural = _('Direcciones')


class ContactInfo(models.Model):
    """
    Modelo para información de contacto
    """
    phone = models.CharField(
        _('Teléfono'),
        max_length=20,
        blank=True,
        help_text=_('Número de teléfono principal')
    )
    mobile = models.CharField(
        _('Celular'),
        max_length=20,
        blank=True,
        help_text=_('Número de celular')
    )
    email = models.EmailField(
        _('Correo electrónico'),
        blank=True,
        help_text=_('Dirección de correo electrónico')
    )
    emergency_contact_name = models.CharField(
        _('Contacto de emergencia'),
        max_length=100,
        blank=True,
        help_text=_('Nombre del contacto de emergencia')
    )
    emergency_contact_phone = models.CharField(
        _('Teléfono de emergencia'),
        max_length=20,
        blank=True,
        help_text=_('Teléfono del contacto de emergencia')
    )
    
    class Meta:
        abstract = True
        verbose_name = _('Información de contacto')
        verbose_name_plural = _('Información de contacto')