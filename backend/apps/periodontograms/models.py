from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.patients.models import Patient


class Periodontogram(models.Model):
    """Modelo para almacenar periodontogramas de pacientes"""
    
    TOOTH_CHOICES = [
        # Dientes superiores (numeración universal)
        (1, 'Molar superior derecho (1)'),
        (2, 'Molar superior derecho (2)'),
        (3, 'Premolar superior derecho (3)'),
        (4, 'Premolar superior derecho (4)'),
        (5, 'Canino superior derecho (5)'),
        (6, 'Incisivo lateral superior derecho (6)'),
        (7, 'Incisivo central superior derecho (7)'),
        (8, 'Incisivo central superior derecho (8)'),
        (9, 'Incisivo central superior izquierdo (9)'),
        (10, 'Incisivo central superior izquierdo (10)'),
        (11, 'Incisivo lateral superior izquierdo (11)'),
        (12, 'Canino superior izquierdo (12)'),
        (13, 'Premolar superior izquierdo (13)'),
        (14, 'Premolar superior izquierdo (14)'),
        (15, 'Molar superior izquierdo (15)'),
        (16, 'Molar superior izquierdo (16)'),
        # Dientes inferiores
        (17, 'Molar inferior izquierdo (17)'),
        (18, 'Molar inferior izquierdo (18)'),
        (19, 'Premolar inferior izquierdo (19)'),
        (20, 'Premolar inferior izquierdo (20)'),
        (21, 'Canino inferior izquierdo (21)'),
        (22, 'Incisivo lateral inferior izquierdo (22)'),
        (23, 'Incisivo central inferior izquierdo (23)'),
        (24, 'Incisivo central inferior izquierdo (24)'),
        (25, 'Incisivo central inferior derecho (25)'),
        (26, 'Incisivo central inferior derecho (26)'),
        (27, 'Incisivo lateral inferior derecho (27)'),
        (28, 'Canino inferior derecho (28)'),
        (29, 'Premolar inferior derecho (29)'),
        (30, 'Premolar inferior derecho (30)'),
        (31, 'Molar inferior derecho (31)'),
        (32, 'Molar inferior derecho (32)'),
    ]
    
    SURFACE_CHOICES = [
        ('mesial', 'Mesial'),
        ('distal', 'Distal'),
        ('vestibular', 'Vestibular'),
        ('lingual', 'Lingual/Palatino'),
    ]
    
    patient = models.ForeignKey(
        Patient, 
        on_delete=models.CASCADE, 
        related_name='periodontograms',
        verbose_name='Paciente'
    )
    tooth_number = models.IntegerField(
        choices=TOOTH_CHOICES,
        verbose_name='Número de diente'
    )
    surface = models.CharField(
        max_length=20,
        choices=SURFACE_CHOICES,
        verbose_name='Superficie'
    )
    
    # Mediciones periodontales
    probing_depth = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(15)],
        verbose_name='Profundidad de sondaje (mm)',
        help_text='Profundidad de la bolsa periodontal en milímetros'
    )
    attachment_level = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(15)],
        verbose_name='Nivel de inserción (mm)',
        help_text='Nivel de inserción clínica en milímetros'
    )
    gingival_margin = models.IntegerField(
        validators=[MinValueValidator(-5), MaxValueValidator(10)],
        verbose_name='Margen gingival (mm)',
        help_text='Posición del margen gingival respecto a la línea cemento-esmalte'
    )
    
    # Indicadores clínicos
    bleeding_on_probing = models.BooleanField(
        default=False,
        verbose_name='Sangrado al sondaje'
    )
    suppuration = models.BooleanField(
        default=False,
        verbose_name='Supuración'
    )
    plaque_index = models.IntegerField(
        choices=[(0, '0 - Sin placa'), (1, '1 - Placa ligera'), (2, '2 - Placa moderada'), (3, '3 - Placa abundante')],
        default=0,
        verbose_name='Índice de placa'
    )
    
    # Movilidad dental
    MOBILITY_CHOICES = [
        (0, '0 - Sin movilidad'),
        (1, '1 - Movilidad leve'),
        (2, '2 - Movilidad moderada'),
        (3, '3 - Movilidad severa'),
    ]
    mobility = models.IntegerField(
        choices=MOBILITY_CHOICES,
        default=0,
        verbose_name='Movilidad dental'
    )
    
    # Notas adicionales
    notes = models.TextField(
        blank=True,
        verbose_name='Observaciones',
        help_text='Observaciones adicionales sobre esta medición'
    )
    
    # Metadatos
    exam_date = models.DateField(
        verbose_name='Fecha del examen'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Creado el'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Actualizado el'
    )
    
    class Meta:
        verbose_name = 'Periodontograma'
        verbose_name_plural = 'Periodontogramas'
        ordering = ['patient', 'tooth_number', 'surface']
        unique_together = ['patient', 'tooth_number', 'surface', 'exam_date']
        indexes = [
            models.Index(fields=['patient', 'exam_date']),
            models.Index(fields=['tooth_number']),
        ]
    
    def __str__(self):
        return f'{self.patient.full_name} - Diente {self.tooth_number} ({self.get_surface_display()})'
    
    @property
    def clinical_attachment_loss(self):
        """Calcula la pérdida de inserción clínica"""
        return self.probing_depth + self.gingival_margin
    
    @property
    def periodontal_status(self):
        """Determina el estado periodontal basado en las mediciones"""
        if self.probing_depth <= 3 and not self.bleeding_on_probing:
            return 'Saludable'
        elif self.probing_depth <= 3 and self.bleeding_on_probing:
            return 'Gingivitis'
        elif 4 <= self.probing_depth <= 5:
            return 'Periodontitis leve'
        elif 6 <= self.probing_depth <= 8:
            return 'Periodontitis moderada'
        else:
            return 'Periodontitis severa'


class PeriodontogramTemplate(models.Model):
    """Plantilla para periodontogramas estandarizados"""
    
    name = models.CharField(
        max_length=100,
        verbose_name='Nombre de la plantilla'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Descripción'
    )
    is_default = models.BooleanField(
        default=False,
        verbose_name='Plantilla por defecto'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Creado el'
    )
    
    class Meta:
        verbose_name = 'Plantilla de Periodontograma'
        verbose_name_plural = 'Plantillas de Periodontograma'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class PeriodontogramReport(models.Model):
    """Reportes de periodontogramas por paciente"""
    
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='periodontogram_reports',
        verbose_name='Paciente'
    )
    exam_date = models.DateField(
        verbose_name='Fecha del examen'
    )
    total_teeth_examined = models.IntegerField(
        verbose_name='Total de dientes examinados'
    )
    healthy_sites = models.IntegerField(
        default=0,
        verbose_name='Sitios saludables'
    )
    gingivitis_sites = models.IntegerField(
        default=0,
        verbose_name='Sitios con gingivitis'
    )
    periodontitis_sites = models.IntegerField(
        default=0,
        verbose_name='Sitios con periodontitis'
    )
    average_probing_depth = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        verbose_name='Profundidad promedio de sondaje'
    )
    bleeding_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        verbose_name='Porcentaje de sangrado'
    )
    plaque_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        verbose_name='Porcentaje de placa'
    )
    
    # Recomendaciones de tratamiento
    treatment_recommendations = models.TextField(
        blank=True,
        verbose_name='Recomendaciones de tratamiento'
    )
    next_visit_date = models.DateField(
        null=True,
        blank=True,
        verbose_name='Próxima cita sugerida'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Creado el'
    )
    
    class Meta:
        verbose_name = 'Reporte de Periodontograma'
        verbose_name_plural = 'Reportes de Periodontograma'
        ordering = ['-exam_date']
        unique_together = ['patient', 'exam_date']
    
    def __str__(self):
        return f'Reporte de {self.patient.full_name} - {self.exam_date}'