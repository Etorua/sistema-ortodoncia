"""
Serializadores para la aplicación de pacientes
"""
from rest_framework import serializers
from .models import Patient
from apps.authentication.models import User


class PatientSerializer(serializers.ModelSerializer):
    """
    Serializador para el modelo Patient
    """
    full_name = serializers.CharField(read_only=True)
    age = serializers.IntegerField(read_only=True)
    
    # Campos del usuario relacionado
    first_name = serializers.CharField(source='user.first_name')
    last_name = serializers.CharField(source='user.last_name')
    email = serializers.EmailField(source='user.email')
    phone = serializers.CharField(source='user.phone', required=False, allow_blank=True)
    mobile = serializers.CharField(source='user.mobile', required=False, allow_blank=True)
    birth_date = serializers.DateField(source='user.birth_date', required=False, allow_null=True)
    gender = serializers.CharField(source='user.gender', required=False, allow_blank=True)
    
    class Meta:
        model = Patient
        fields = [
            'id', 'full_name', 'age', 'first_name', 'last_name', 'email', 
            'phone', 'mobile', 'birth_date', 'gender', 'medical_history', 
            'allergies', 'current_medications', 'referred_by', 
            'insurance_provider', 'insurance_number', 'notes',
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def update(self, instance, validated_data):
        # Extraer datos del usuario
        user_data = validated_data.pop('user', {})
        
        # Actualizar campos del usuario
        for attr, value in user_data.items():
            setattr(instance.user, attr, value)
        instance.user.save()
        
        # Actualizar campos del paciente
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        return instance


class PatientListSerializer(serializers.ModelSerializer):
    """
    Serializador simplificado para listado de pacientes
    """
    full_name = serializers.CharField(read_only=True)
    age = serializers.IntegerField(read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    phone = serializers.CharField(source='user.phone', read_only=True)
    
    class Meta:
        model = Patient
        fields = [
            'id', 'full_name', 'age', 'email', 'phone', 
            'is_active', 'created_at'
        ]