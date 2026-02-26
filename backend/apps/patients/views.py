"""
Vistas para la aplicación de pacientes
"""
from rest_framework import viewsets, permissions, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Patient
from .serializers import PatientSerializer, PatientListSerializer
from apps.core.permissions import IsDoctorOrAdmin, IsReceptionistOrAbove


class PatientViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestionar pacientes
    """
    queryset = Patient.objects.select_related('user').all()
    serializer_class = PatientSerializer
    permission_classes = [permissions.IsAuthenticated, IsReceptionistOrAbove]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_active', 'user__gender']
    search_fields = ['user__first_name', 'user__last_name', 'user__email', 'user__phone']
    ordering_fields = ['user__first_name', 'user__last_name', 'created_at']
    ordering = ['user__last_name', 'user__first_name']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return PatientListSerializer
        return PatientSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Si es un paciente, solo puede ver su propio perfil
        if self.request.user.role == 'patient':
            return queryset.filter(user=self.request.user)
        
        return queryset
    
    @action(detail=True, methods=['get'], permission_classes=[IsReceptionistOrAbove])
    def medical_summary(self, request, pk=None):
        """
        Obtiene un resumen médico del paciente
        """
        patient = self.get_object()
        
        # Aquí puedes agregar lógica para generar un resumen médico
        # Por ahora, retornamos información básica
        summary = {
            'patient': PatientSerializer(patient).data,
            'appointments_count': 0,  # Se actualizará cuando tengamos el modelo de citas
            'treatments_count': 0,    # Se actualizará cuando tengamos el modelo de tratamientos
            'last_visit': None,       # Se actualizará cuando tengamos el modelo de citas
        }
        
        return Response(summary)
    
    @action(detail=False, methods=['get'])
    def my_profile(self, request):
        """
        Permite a un paciente obtener su propio perfil
        """
        if request.user.role != 'patient':
            return Response({'error': 'Solo disponible para pacientes'}, status=403)
        
        try:
            patient = Patient.objects.get(user=request.user)
            serializer = self.get_serializer(patient)
            return Response(serializer.data)
        except Patient.DoesNotExist:
            return Response({'error': 'Perfil de paciente no encontrado'}, status=404)