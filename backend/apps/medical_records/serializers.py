"""
Serializers para expedientes médicos electrónicos
"""
from rest_framework import serializers
from django.utils import timezone
from datetime import datetime, timedelta

from .models import (
    MedicalRecord, Odontogram, Periodontogram, Consent, MedicalRecordAttachment
)
from apps.patients.serializers import PatientListSerializer
from apps.authentication.serializers import UserSerializer


class MedicalRecordSerializer(serializers.ModelSerializer):
    """
    Serializer para expedientes médicos
    """
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    patient_details = PatientListSerializer(source='patient', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    
    class Meta:
        model = MedicalRecord
        fields = [
            'id', 'patient', 'patient_name', 'patient_details',
            'blood_type', 'allergies', 'current_medications', 'medical_conditions',
            'family_history', 'previous_orthodontic_treatment', 'previous_orthodontic_details',
            'oral_hygiene_habits', 'harmful_habits', 'chief_complaint',
            'facial_analysis', 'intraoral_examination',
            'created_by', 'created_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']
    
    def validate_facial_analysis(self, value):
        """
        Valida que el análisis facial tenga estructura correcta
        """
        if value and not isinstance(value, dict):
            raise serializers.ValidationError("El análisis facial debe ser un objeto JSON válido")
        return value
    
    def validate_intraoral_examination(self, value):
        """
        Valida que el examen intraoral tenga estructura correcta
        """
        if value and not isinstance(value, dict):
            raise serializers.ValidationError("El examen intraoral debe ser un objeto JSON válido")
        return value


class MedicalRecordListSerializer(serializers.ModelSerializer):
    """
    Serializer optimizado para listado de expedientes médicos
    """
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    patient_id_number = serializers.CharField(source='patient.id_number', read_only=True)
    has_allergies = serializers.SerializerMethodField()
    last_update = serializers.DateTimeField(source='updated_at', read_only=True)
    
    class Meta:
        model = MedicalRecord
        fields = [
            'id', 'patient', 'patient_name', 'patient_id_number',
            'blood_type', 'has_allergies', 'previous_orthodontic_treatment',
            'last_update', 'created_at'
        ]
    
    def get_has_allergies(self, obj):
        return bool(obj.allergies and obj.allergies.strip())


class OdontogramSerializer(serializers.ModelSerializer):
    """
    Serializer para odontogramas
    """
    patient_name = serializers.CharField(source='medical_record.patient.user.get_full_name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    
    class Meta:
        model = Odontogram
        fields = [
            'id', 'medical_record', 'patient_name', 'date_created',
            'teeth_data', 'observations', 'created_by', 'created_by_name',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']
    
    def validate_teeth_data(self, value):
        """
        Valida que los datos de dientes tengan estructura correcta
        """
        if value and not isinstance(value, dict):
            raise serializers.ValidationError("Los datos de dientes deben ser un objeto JSON válido")
        
        # Validar números de dientes según notación FDI (11-18, 21-28, 31-38, 41-48)
        valid_tooth_numbers = []
        for quadrant in [1, 2, 3, 4]:
            for tooth in range(1, 9):
                valid_tooth_numbers.append(f"{quadrant}{tooth}")
        
        if value:
            for tooth_number in value.keys():
                if tooth_number not in valid_tooth_numbers:
                    raise serializers.ValidationError(
                        f"Número de diente inválido: {tooth_number}. "
                        f"Use notación FDI (11-18, 21-28, 31-38, 41-48)"
                    )
        
        return value
    
    def create(self, validated_data):
        """
        Crea un nuevo odontograma
        """
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


class PeriodontogramSerializer(serializers.ModelSerializer):
    """
    Serializer para periodontogramas
    """
    patient_name = serializers.CharField(source='medical_record.patient.user.get_full_name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    
    class Meta:
        model = Periodontogram
        fields = [
            'id', 'medical_record', 'patient_name', 'date_created',
            'plaque_index', 'gingival_index', 'probing_depths', 'bleeding_on_probing',
            'clinical_attachment_level', 'tooth_mobility', 'overall_gingival_condition',
            'observations', 'treatment_plan', 'created_by', 'created_by_name',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']
    
    def validate_plaque_index(self, value):
        """
        Valida que el índice de placa esté en rango válido
        """
        if value is not None and (value < 0 or value > 100):
            raise serializers.ValidationError("El índice de placa debe estar entre 0 y 100%")
        return value
    
    def validate_gingival_index(self, value):
        """
        Valida que el índice gingival esté en rango válido
        """
        if value is not None and (value < 0 or value > 3):
            raise serializers.ValidationError("El índice gingival debe estar entre 0 y 3")
        return value
    
    def validate_probing_depths(self, value):
        """
        Valida las profundidades de sondaje
        """
        if value and not isinstance(value, dict):
            raise serializers.ValidationError("Las profundidades de sondaje deben ser un objeto JSON válido")
        return value
    
    def create(self, validated_data):
        """
        Crea un nuevo periodontograma
        """
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


class ConsentSerializer(serializers.ModelSerializer):
    """
    Serializer para consentimientos informados
    """
    patient_name = serializers.CharField(source='medical_record.patient.user.get_full_name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    signed_by_name = serializers.CharField(source='signed_by.get_full_name', read_only=True)
    is_expired = serializers.SerializerMethodField()
    can_be_signed = serializers.SerializerMethodField()
    days_until_expiry = serializers.SerializerMethodField()
    
    # Explicitly define signing_ip as CharField to avoid DRF IP field issues
    signing_ip = serializers.CharField(read_only=True, allow_null=True, required=False)
    
    class Meta:
        model = Consent
        fields = [
            'id', 'medical_record', 'patient_name', 'consent_type', 'title',
            'content', 'status', 'created_date', 'signed_date', 'expiry_date',
            'patient_signature', 'witness_signature', 'doctor_signature',
            'signing_ip', 'user_agent', 'created_by', 'created_by_name',
            'signed_by', 'signed_by_name', 'is_expired', 'can_be_signed',
            'days_until_expiry'
        ]
        read_only_fields = [
            'id', 'created_date', 'signed_date', 'created_by', 'signed_by',
            'signing_ip', 'user_agent'
        ]
    
    def get_is_expired(self, obj):
        return obj.is_expired()
    
    def get_can_be_signed(self, obj):
        return obj.can_be_signed()
    
    def get_days_until_expiry(self, obj):
        if obj.expiry_date:
            delta = obj.expiry_date.date() - timezone.now().date()
            return delta.days
        return None
    
    def validate_expiry_date(self, value):
        """
        Valida que la fecha de expiración sea futura
        """
        if value and value <= timezone.now():
            raise serializers.ValidationError("La fecha de expiración debe ser futura")
        return value
    
    def create(self, validated_data):
        """
        Crea un nuevo consentimiento
        """
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


class ConsentListSerializer(serializers.ModelSerializer):
    """
    Serializer optimizado para listado de consentimientos
    """
    patient_name = serializers.CharField(source='medical_record.patient.user.get_full_name', read_only=True)
    is_expired = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Consent
        fields = [
            'id', 'medical_record', 'patient_name', 'consent_type',
            'title', 'status', 'status_display', 'created_date',
            'expiry_date', 'is_expired'
        ]
    
    def get_is_expired(self, obj):
        return obj.is_expired()


class ConsentSigningSerializer(serializers.ModelSerializer):
    """
    Serializer para firmar consentimientos
    """
    class Meta:
        model = Consent
        fields = [
            'patient_signature', 'witness_signature', 'doctor_signature'
        ]
    
    def validate(self, data):
        """
        Valida que el consentimiento pueda ser firmado
        """
        consent = self.instance
        if not consent.can_be_signed():
            raise serializers.ValidationError(
                "Este consentimiento no puede ser firmado en su estado actual"
            )
        return data
    
    def update(self, instance, validated_data):
        """
        Actualiza el consentimiento con la información de firma
        """
        request = self.context.get('request')
        
        # Actualizar datos de la firma
        instance.status = 'signed'
        instance.signed_date = timezone.now()
        instance.signed_by = request.user if request else None
        
        # Capturar datos de auditoría si hay request
        if request:
            instance.signing_ip = self._get_client_ip(request)
            instance.user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        # Actualizar firmas
        for field, value in validated_data.items():
            setattr(instance, field, value)
        
        instance.save()
        return instance
    
    def _get_client_ip(self, request):
        """
        Obtiene la IP del cliente
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class MedicalRecordAttachmentSerializer(serializers.ModelSerializer):
    """
    Serializer para archivos adjuntos del expediente médico
    """
    patient_name = serializers.CharField(source='medical_record.patient.user.get_full_name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    file_url = serializers.SerializerMethodField()
    file_size_human = serializers.SerializerMethodField()
    
    class Meta:
        model = MedicalRecordAttachment
        fields = [
            'id', 'medical_record', 'patient_name', 'attachment_type',
            'title', 'description', 'file', 'file_url', 'file_size',
            'file_size_human', 'mime_type', 'date_taken',
            'created_by', 'created_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'file_size', 'mime_type', 'created_by', 'created_at', 'updated_at']
    
    def get_file_url(self, obj):
        """
        Obtiene la URL del archivo
        """
        if obj.file:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.file.url)
            return obj.file.url
        return None
    
    def get_file_size_human(self, obj):
        """
        Convierte el tamaño del archivo a formato legible
        """
        if obj.file_size:
            size = obj.file_size
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size < 1024:
                    return f"{size:.1f} {unit}"
                size /= 1024
            return f"{size:.1f} TB"
        return None
    
    def create(self, validated_data):
        """
        Crea un nuevo archivo adjunto
        """
        validated_data['created_by'] = self.context['request'].user
        
        # Auto-detectar tipo MIME si no se proporciona
        file = validated_data.get('file')
        if file and hasattr(file, 'content_type'):
            validated_data['mime_type'] = file.content_type
        
        return super().create(validated_data)


class MedicalRecordSummarySerializer(serializers.ModelSerializer):
    """
    Serializer para resumen de expediente médico
    """
    patient_details = PatientListSerializer(source='patient', read_only=True)
    odontograms_count = serializers.SerializerMethodField()
    periodontograms_count = serializers.SerializerMethodField()
    consents_count = serializers.SerializerMethodField()
    attachments_count = serializers.SerializerMethodField()
    last_odontogram_date = serializers.SerializerMethodField()
    last_periodontogram_date = serializers.SerializerMethodField()
    pending_consents = serializers.SerializerMethodField()
    
    class Meta:
        model = MedicalRecord
        fields = [
            'id', 'patient_details', 'blood_type', 'has_allergies',
            'previous_orthodontic_treatment', 'chief_complaint',
            'odontograms_count', 'periodontograms_count', 'consents_count',
            'attachments_count', 'last_odontogram_date', 'last_periodontogram_date',
            'pending_consents', 'created_at', 'updated_at'
        ]
    
    def get_odontograms_count(self, obj):
        return obj.odontograms.count()
    
    def get_periodontograms_count(self, obj):
        return obj.periodontograms.count()
    
    def get_consents_count(self, obj):
        return obj.consents.count()
    
    def get_attachments_count(self, obj):
        return obj.attachments.count()
    
    def get_last_odontogram_date(self, obj):
        last_odontogram = obj.odontograms.first()
        return last_odontogram.date_created if last_odontogram else None
    
    def get_last_periodontogram_date(self, obj):
        last_periodontogram = obj.periodontograms.first()
        return last_periodontogram.date_created if last_periodontogram else None
    
    def get_pending_consents(self, obj):
        return obj.consents.filter(status='pending').count()