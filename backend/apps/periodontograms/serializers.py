from rest_framework import serializers
from .models import Periodontogram, PeriodontogramTemplate, PeriodontogramReport


class PeriodontogramSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    tooth_display = serializers.CharField(source='get_tooth_number_display', read_only=True)
    surface_display = serializers.CharField(source='get_surface_display', read_only=True)
    periodontal_status = serializers.CharField(read_only=True)
    clinical_attachment_loss = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Periodontogram
        fields = [
            'id', 'patient', 'patient_name', 'tooth_number', 'tooth_display',
            'surface', 'surface_display', 'probing_depth', 'attachment_level',
            'gingival_margin', 'bleeding_on_probing', 'suppuration', 'plaque_index',
            'mobility', 'notes', 'exam_date', 'periodontal_status',
            'clinical_attachment_loss', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class PeriodontogramTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = PeriodontogramTemplate
        fields = ['id', 'name', 'description', 'is_default', 'created_at']
        read_only_fields = ['created_at']


class PeriodontogramReportSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    
    class Meta:
        model = PeriodontogramReport
        fields = [
            'id', 'patient', 'patient_name', 'exam_date', 'total_teeth_examined',
            'healthy_sites', 'gingivitis_sites', 'periodontitis_sites',
            'average_probing_depth', 'bleeding_percentage', 'plaque_percentage',
            'treatment_recommendations', 'next_visit_date', 'created_at'
        ]
        read_only_fields = ['created_at']