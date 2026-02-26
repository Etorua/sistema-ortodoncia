"""
Modelos para expedientes médicos electrónicos
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
import json

User = get_user_model()


class MedicalRecord(models.Model):
    """
    Modelo para expediente médico del paciente
    """
    BLOOD_TYPE_CHOICES = [
        ('A+', 'A positivo'),
        ('A-', 'A negativo'),
        ('B+', 'B positivo'),
        ('B-', 'B negativo'),
        ('AB+', 'AB positivo'),
        ('AB-', 'AB negativo'),
        ('O+', 'O positivo'),
        ('O-', 'O negativo'),
        ('unknown', 'Desconocido')
    ]
    
    # Relación con el paciente
    patient = models.OneToOneField(
        'patients.Patient',
        on_delete=models.CASCADE,
        related_name='medical_record',
        verbose_name='Paciente'
    )
    
    # Información médica general
    blood_type = models.CharField(
        max_length=10,
        choices=BLOOD_TYPE_CHOICES,
        default='unknown',
        verbose_name='Tipo de sangre'
    )
    
    allergies = models.TextField(
        blank=True,
        null=True,
        verbose_name='Alergias',
        help_text='Alergias conocidas del paciente'
    )
    
    current_medications = models.TextField(
        blank=True,
        null=True,
        verbose_name='Medicamentos actuales',
        help_text='Medicamentos que está tomando actualmente'
    )
    
    medical_conditions = models.TextField(
        blank=True,
        null=True,
        verbose_name='Condiciones médicas',
        help_text='Enfermedades o condiciones médicas relevantes'
    )
    
    family_history = models.TextField(
        blank=True,
        null=True,
        verbose_name='Antecedentes familiares',
        help_text='Historia médica familiar relevante'
    )
    
    # Historia dental específica
    previous_orthodontic_treatment = models.BooleanField(
        default=False,
        verbose_name='Tratamiento ortodóntico previo'
    )
    
    previous_orthodontic_details = models.TextField(
        blank=True,
        null=True,
        verbose_name='Detalles de tratamiento previo',
        help_text='Detalles del tratamiento ortodóntico anterior'
    )
    
    oral_hygiene_habits = models.TextField(
        blank=True,
        null=True,
        verbose_name='Hábitos de higiene oral',
        help_text='Rutina de cepillado, uso de hilo dental, etc.'
    )
    
    harmful_habits = models.TextField(
        blank=True,
        null=True,
        verbose_name='Hábitos perjudiciales',
        help_text='Chuparse el dedo, morder objetos, bruxismo, etc.'
    )
    
    # Información del examen inicial
    chief_complaint = models.TextField(
        blank=True,
        null=True,
        verbose_name='Motivo de consulta principal',
        help_text='Razón principal por la que el paciente busca tratamiento'
    )
    
    facial_analysis = models.JSONField(
        default=dict,
        blank=True,
        verbose_name='Análisis facial',
        help_text='Evaluación de simetría, perfil, sonrisa, etc.'
    )
    
    intraoral_examination = models.JSONField(
        default=dict,
        blank=True,
        verbose_name='Examen intraoral',
        help_text='Evaluación de tejidos blandos, encías, etc.'
    )
    
    # Metadatos
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_medical_records',
        verbose_name='Creado por'
    )
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Creado en')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Actualizado en')
    
    class Meta:
        verbose_name = 'Expediente médico'
        verbose_name_plural = 'Expedientes médicos'
        
    def __str__(self):
        return f"Expediente de {self.patient.user.get_full_name()}"


class Odontogram(models.Model):
    """
    Modelo para odontograma digital
    """
    TOOTH_STATUS_CHOICES = [
        ('healthy', 'Sano'),
        ('caries', 'Caries'),
        ('filled', 'Obturado'),
        ('crown', 'Corona'),
        ('missing', 'Ausente'),
        ('extracted', 'Extraído'),
        ('impacted', 'Impactado'),
        ('root_canal', 'Endodoncia'),
        ('prosthetic', 'Protésico'),
        ('fractured', 'Fracturado'),
        ('mobile', 'Con movilidad'),
    ]
    
    # Relación con el expediente médico
    medical_record = models.ForeignKey(
        MedicalRecord,
        on_delete=models.CASCADE,
        related_name='odontograms',
        verbose_name='Expediente médico'
    )
    
    # Información del odontograma
    date_created = models.DateField(
        default=timezone.now,
        verbose_name='Fecha de creación'
    )
    
    # Datos de los dientes (JSON con estructura de 32 dientes)
    teeth_data = models.JSONField(
        default=dict,
        verbose_name='Datos de dientes',
        help_text='Estado de cada diente del 11 al 48 según numeración FDI'
    )
    
    # Observaciones generales
    observations = models.TextField(
        blank=True,
        null=True,
        verbose_name='Observaciones',
        help_text='Notas adicionales sobre el estado dental'
    )
    
    # Metadatos
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_odontograms',
        verbose_name='Creado por'
    )
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Creado en')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Actualizado en')
    
    class Meta:
        verbose_name = 'Odontograma'
        verbose_name_plural = 'Odontogramas'
        ordering = ['-date_created']
        
    def __str__(self):
        return f"Odontograma de {self.medical_record.patient.user.get_full_name()} - {self.date_created}"
    
    def get_tooth_status(self, tooth_number):
        """
        Obtiene el estado de un diente específico
        """
        return self.teeth_data.get(str(tooth_number), {'status': 'healthy'})
    
    def set_tooth_status(self, tooth_number, status, notes=''):
        """
        Establece el estado de un diente específico
        """
        if not self.teeth_data:
            self.teeth_data = {}
        
        self.teeth_data[str(tooth_number)] = {
            'status': status,
            'notes': notes,
            'updated_at': timezone.now().isoformat()
        }


class Periodontogram(models.Model):
    """
    Modelo para periodontograma (estado de las encías y periodonto)
    """
    GINGIVAL_CONDITION_CHOICES = [
        ('healthy', 'Sano'),
        ('gingivitis', 'Gingivitis'),
        ('mild_periodontitis', 'Periodontitis leve'),
        ('moderate_periodontitis', 'Periodontitis moderada'),
        ('severe_periodontitis', 'Periodontitis severa'),
    ]
    
    # Relación con el expediente médico
    medical_record = models.ForeignKey(
        MedicalRecord,
        on_delete=models.CASCADE,
        related_name='periodontograms',
        verbose_name='Expediente médico'
    )
    
    # Información del periodontograma
    date_created = models.DateField(
        default=timezone.now,
        verbose_name='Fecha de creación'
    )
    
    # Índice de placa bacteriana
    plaque_index = models.FloatField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        null=True,
        blank=True,
        verbose_name='Índice de placa (%)',
        help_text='Porcentaje de superficies con placa bacteriana'
    )
    
    # Índice gingival
    gingival_index = models.FloatField(
        validators=[MinValueValidator(0), MaxValueValidator(3)],
        null=True,
        blank=True,
        verbose_name='Índice gingival',
        help_text='Escala de 0 a 3 según Löe & Silness'
    )
    
    # Datos de profundidad de sondaje por diente
    probing_depths = models.JSONField(
        default=dict,
        verbose_name='Profundidades de sondaje',
        help_text='Mediciones de bolsas periodontales por diente'
    )
    
    # Sangrado al sondaje
    bleeding_on_probing = models.JSONField(
        default=dict,
        verbose_name='Sangrado al sondaje',
        help_text='Presencia de sangrado por sitio de sondaje'
    )
    
    # Nivel de inserción clínica
    clinical_attachment_level = models.JSONField(
        default=dict,
        blank=True,
        verbose_name='Nivel de inserción clínica',
        help_text='Pérdida de inserción periodontal'
    )
    
    # Movilidad dental
    tooth_mobility = models.JSONField(
        default=dict,
        blank=True,
        verbose_name='Movilidad dental',
        help_text='Grado de movilidad de cada diente (0-3)'
    )
    
    # Condición gingival general
    overall_gingival_condition = models.CharField(
        max_length=30,
        choices=GINGIVAL_CONDITION_CHOICES,
        default='healthy',
        verbose_name='Condición gingival general'
    )
    
    # Observaciones
    observations = models.TextField(
        blank=True,
        null=True,
        verbose_name='Observaciones',
        help_text='Notas sobre el estado periodontal'
    )
    
    # Plan de tratamiento periodontal
    treatment_plan = models.TextField(
        blank=True,
        null=True,
        verbose_name='Plan de tratamiento periodontal',
        help_text='Recomendaciones de tratamiento periodontal'
    )
    
    # Metadatos
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_periodontograms',
        verbose_name='Creado por'
    )
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Creado en')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Actualizado en')
    
    class Meta:
        verbose_name = 'Periodontograma'
        verbose_name_plural = 'Periodontogramas'
        ordering = ['-date_created']
        
    def __str__(self):
        return f"Periodontograma de {self.medical_record.patient.user.get_full_name()} - {self.date_created}"


class Consent(models.Model):
    """
    Modelo para consentimientos informados digitales
    """
    CONSENT_TYPES = [
        ('orthodontic_treatment', 'Tratamiento Ortodóntico'),
        ('extraction', 'Extracción Dental'),
        ('surgery', 'Cirugía Oral'),
        ('radiographs', 'Estudios Radiográficos'),
        ('photography', 'Fotografías Clínicas'),
        ('anesthesia', 'Anestesia'),
        ('data_processing', 'Tratamiento de Datos'),
        ('general_treatment', 'Tratamiento General'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pendiente'),
        ('signed', 'Firmado'),
        ('declined', 'Rechazado'),
        ('expired', 'Expirado'),
    ]
    
    # Relación con el expediente médico
    medical_record = models.ForeignKey(
        MedicalRecord,
        on_delete=models.CASCADE,
        related_name='consents',
        verbose_name='Expediente médico'
    )
    
    # Información del consentimiento
    consent_type = models.CharField(
        max_length=30,
        choices=CONSENT_TYPES,
        verbose_name='Tipo de consentimiento'
    )
    
    title = models.CharField(
        max_length=200,
        verbose_name='Título del consentimiento'
    )
    
    content = models.TextField(
        verbose_name='Contenido del consentimiento',
        help_text='Texto completo del consentimiento informado'
    )
    
    # Estado y fechas
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='Estado'
    )
    
    created_date = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha de creación'
    )
    
    signed_date = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha de firma'
    )
    
    expiry_date = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha de expiración'
    )
    
    # Información de la firma digital
    patient_signature = models.TextField(
        blank=True,
        null=True,
        verbose_name='Firma del paciente',
        help_text='Datos de la firma digital del paciente'
    )
    
    witness_signature = models.TextField(
        blank=True,
        null=True,
        verbose_name='Firma del testigo',
        help_text='Datos de la firma digital del testigo'
    )
    
    doctor_signature = models.TextField(
        blank=True,
        null=True,
        verbose_name='Firma del doctor',
        help_text='Datos de la firma digital del doctor'
    )
    
    # IP y datos de auditoría
    signing_ip = models.GenericIPAddressField(
        protocol='both',  # Explicitly specify both IPv4 and IPv6
        null=True,
        blank=True,
        verbose_name='IP de firma',
        help_text='Dirección IP desde la que se firmó'
    )
    
    user_agent = models.TextField(
        blank=True,
        null=True,
        verbose_name='User Agent',
        help_text='Información del navegador utilizado'
    )
    
    # Metadatos
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_consents',
        verbose_name='Creado por'
    )
    
    signed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='signed_consents',
        verbose_name='Firmado por'
    )
    
    class Meta:
        verbose_name = 'Consentimiento informado'
        verbose_name_plural = 'Consentimientos informados'
        ordering = ['-created_date']
        indexes = [
            models.Index(fields=['medical_record', 'consent_type']),
            models.Index(fields=['status', 'created_date']),
        ]
        
    def __str__(self):
        return f"{self.title} - {self.medical_record.patient.user.get_full_name()}"
    
    def is_expired(self):
        """
        Verifica si el consentimiento ha expirado
        """
        if self.expiry_date:
            return timezone.now() > self.expiry_date
        return False
    
    def can_be_signed(self):
        """
        Verifica si el consentimiento puede ser firmado
        """
        return (
            self.status == 'pending' and
            not self.is_expired()
        )


class MedicalRecordAttachment(models.Model):
    """
    Modelo para adjuntos del expediente médico (radiografías, fotografías, etc.)
    """
    ATTACHMENT_TYPES = [
        ('radiograph', 'Radiografía'),
        ('photograph', 'Fotografía'),
        ('model', 'Modelo de estudio'),
        ('document', 'Documento'),
        ('lab_result', 'Resultado de laboratorio'),
        ('other', 'Otro'),
    ]
    
    # Relación con el expediente médico
    medical_record = models.ForeignKey(
        MedicalRecord,
        on_delete=models.CASCADE,
        related_name='attachments',
        verbose_name='Expediente médico'
    )
    
    # Información del archivo
    attachment_type = models.CharField(
        max_length=20,
        choices=ATTACHMENT_TYPES,
        verbose_name='Tipo de archivo'
    )
    
    title = models.CharField(
        max_length=200,
        verbose_name='Título del archivo'
    )
    
    description = models.TextField(
        blank=True,
        null=True,
        verbose_name='Descripción',
        help_text='Descripción del contenido del archivo'
    )
    
    file = models.FileField(
        upload_to='medical_records/%Y/%m/',
        verbose_name='Archivo',
        help_text='Archivo adjunto (imagen, PDF, etc.)'
    )
    
    file_size = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name='Tamaño del archivo (bytes)'
    )
    
    mime_type = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name='Tipo MIME'
    )
    
    # Metadatos
    date_taken = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha de toma',
        help_text='Fecha en que se tomó la radiografía/fotografía'
    )
    
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='uploaded_attachments',
        verbose_name='Subido por'
    )
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Subido en')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Actualizado en')
    
    class Meta:
        verbose_name = 'Archivo adjunto'
        verbose_name_plural = 'Archivos adjuntos'
        ordering = ['-created_at']
        
    def __str__(self):
        return f"{self.title} - {self.medical_record.patient.user.get_full_name()}"
    
    def save(self, *args, **kwargs):
        if self.file:
            self.file_size = self.file.size
        super().save(*args, **kwargs)