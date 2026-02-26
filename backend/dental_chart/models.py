from django.db import models
from django.contrib.auth import get_user_model
from apps.patients.models import Patient

User = get_user_model()

class DentalChart(models.Model):
    """Modelo para el odontograma de un paciente"""
    
    patient = models.ForeignKey(
        Patient, 
        on_delete=models.CASCADE,
        related_name='dental_charts',
        verbose_name='Paciente'
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='created_dental_charts',
        verbose_name='Creado por'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de creación')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Última actualización')
    notes = models.TextField(blank=True, verbose_name='Notas generales')
    
    class Meta:
        verbose_name = 'Odontograma'
        verbose_name_plural = 'Odontogramas'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Odontograma de {self.patient.get_full_name()} - {self.created_at.date()}"

class ToothCondition(models.Model):
    """Modelo para las condiciones/estados de los dientes"""
    
    TOOTH_CONDITIONS = [
        ('healthy', 'Sano'),
        ('caries', 'Caries'),
        ('restoration', 'Restauración'),
        ('crown', 'Corona'),
        ('extraction', 'Extracción'),
        ('implant', 'Implante'),
        ('endodontics', 'Endodoncia'),
        ('fracture', 'Fractura'),
        ('mobility', 'Movilidad'),
        ('absent', 'Ausente'),
        ('bridge', 'Puente'),
        ('orthodontic', 'Aparatología ortodóntica'),
    ]
    
    name = models.CharField(max_length=50, choices=TOOTH_CONDITIONS, unique=True)
    color = models.CharField(max_length=7, help_text='Color en formato hexadecimal (#RRGGBB)')
    description = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'Condición dental'
        verbose_name_plural = 'Condiciones dentales'
    
    def __str__(self):
        return self.get_name_display()

class ToothStatus(models.Model):
    """Modelo para el estado de cada diente en un odontograma específico"""
    
    TOOTH_NUMBERS = [
        # Dentición permanente superior
        (11, '11 - Incisivo central superior derecho'),
        (12, '12 - Incisivo lateral superior derecho'),
        (13, '13 - Canino superior derecho'),
        (14, '14 - Primer premolar superior derecho'),
        (15, '15 - Segundo premolar superior derecho'),
        (16, '16 - Primer molar superior derecho'),
        (17, '17 - Segundo molar superior derecho'),
        (18, '18 - Tercer molar superior derecho'),
        (21, '21 - Incisivo central superior izquierdo'),
        (22, '22 - Incisivo lateral superior izquierdo'),
        (23, '23 - Canino superior izquierdo'),
        (24, '24 - Primer premolar superior izquierdo'),
        (25, '25 - Segundo premolar superior izquierdo'),
        (26, '26 - Primer molar superior izquierdo'),
        (27, '27 - Segundo molar superior izquierdo'),
        (28, '28 - Tercer molar superior izquierdo'),
        # Dentición permanente inferior
        (31, '31 - Incisivo central inferior izquierdo'),
        (32, '32 - Incisivo lateral inferior izquierdo'),
        (33, '33 - Canino inferior izquierdo'),
        (34, '34 - Primer premolar inferior izquierdo'),
        (35, '35 - Segundo premolar inferior izquierdo'),
        (36, '36 - Primer molar inferior izquierdo'),
        (37, '37 - Segundo molar inferior izquierdo'),
        (38, '38 - Tercer molar inferior izquierdo'),
        (41, '41 - Incisivo central inferior derecho'),
        (42, '42 - Incisivo lateral inferior derecho'),
        (43, '43 - Canino inferior derecho'),
        (44, '44 - Primer premolar inferior derecho'),
        (45, '45 - Segundo premolar inferior derecho'),
        (46, '46 - Primer molar inferior derecho'),
        (47, '47 - Segundo molar inferior derecho'),
        (48, '48 - Tercer molar inferior derecho'),
    ]
    
    dental_chart = models.ForeignKey(
        DentalChart,
        on_delete=models.CASCADE,
        related_name='tooth_statuses'
    )
    tooth_number = models.IntegerField(choices=TOOTH_NUMBERS)
    condition = models.ForeignKey(
        ToothCondition,
        on_delete=models.PROTECT,
        related_name='tooth_statuses'
    )
    notes = models.TextField(blank=True, verbose_name='Notas específicas')
    surface_mesial = models.BooleanField(default=False, verbose_name='Superficie mesial afectada')
    surface_distal = models.BooleanField(default=False, verbose_name='Superficie distal afectada')
    surface_oclusal = models.BooleanField(default=False, verbose_name='Superficie oclusal afectada')
    surface_vestibular = models.BooleanField(default=False, verbose_name='Superficie vestibular afectada')
    surface_lingual = models.BooleanField(default=False, verbose_name='Superficie lingual afectada')
    
    class Meta:
        verbose_name = 'Estado del diente'
        verbose_name_plural = 'Estados de los dientes'
        unique_together = ['dental_chart', 'tooth_number']
    
    def __str__(self):
        return f"Diente {self.tooth_number} - {self.condition.get_name_display()}"
