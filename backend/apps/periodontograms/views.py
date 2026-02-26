from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Count, Avg, Q
from .models import Periodontogram, PeriodontogramTemplate, PeriodontogramReport
from .serializers import (
    PeriodontogramSerializer, 
    PeriodontogramTemplateSerializer, 
    PeriodontogramReportSerializer
)


class PeriodontogramViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestionar periodontogramas
    """
    queryset = Periodontogram.objects.all()
    serializer_class = PeriodontogramSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = [
        'patient', 'tooth_number', 'surface', 'exam_date', 
        'bleeding_on_probing', 'mobility', 'plaque_index'
    ]
    search_fields = ['patient__first_name', 'patient__last_name', 'notes']
    ordering_fields = ['exam_date', 'tooth_number', 'probing_depth']
    ordering = ['-exam_date', 'tooth_number']
    
    def get_queryset(self):
        return super().get_queryset().select_related('patient')
    
    @action(detail=False, methods=['get'])
    def by_patient(self, request):
        """Obtener periodontogramas por paciente"""
        patient_id = request.query_params.get('patient_id')
        if not patient_id:
            return Response({'error': 'patient_id es requerido'}, status=400)
        
        periodontograms = self.get_queryset().filter(patient_id=patient_id)
        serializer = self.get_serializer(periodontograms, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Estadísticas generales de periodontogramas"""
        stats = {
            'total_measurements': self.get_queryset().count(),
            'patients_with_data': self.get_queryset().values('patient').distinct().count(),
            'avg_probing_depth': self.get_queryset().aggregate(
                avg=Avg('probing_depth')
            )['avg'] or 0,
            'bleeding_sites': self.get_queryset().filter(
                bleeding_on_probing=True
            ).count(),
            'mobility_cases': self.get_queryset().filter(
                mobility__gt=0
            ).count(),
        }
        return Response(stats)


class PeriodontogramTemplateViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestionar plantillas de periodontograma
    """
    queryset = PeriodontogramTemplate.objects.all()
    serializer_class = PeriodontogramTemplateSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']
    
    @action(detail=False, methods=['get'])
    def default(self, request):
        """Obtener la plantilla por defecto"""
        try:
            template = self.get_queryset().get(is_default=True)
            serializer = self.get_serializer(template)
            return Response(serializer.data)
        except PeriodontogramTemplate.DoesNotExist:
            return Response({'error': 'No hay plantilla por defecto configurada'}, status=404)


class PeriodontogramReportViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestionar reportes de periodontograma
    """
    queryset = PeriodontogramReport.objects.all()
    serializer_class = PeriodontogramReportSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['patient', 'exam_date']
    search_fields = ['patient__first_name', 'patient__last_name', 'treatment_recommendations']
    ordering_fields = ['exam_date', 'bleeding_percentage', 'plaque_percentage']
    ordering = ['-exam_date']
    
    def get_queryset(self):
        return super().get_queryset().select_related('patient')
    
    @action(detail=False, methods=['get'])
    def by_patient(self, request):
        """Obtener reportes por paciente"""
        patient_id = request.query_params.get('patient_id')
        if not patient_id:
            return Response({'error': 'patient_id es requerido'}, status=400)
        
        reports = self.get_queryset().filter(patient_id=patient_id)
        serializer = self.get_serializer(reports, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def pending_visits(self, request):
        """Reportes con visitas pendientes"""
        from datetime import date, timedelta
        
        upcoming_date = date.today() + timedelta(days=30)
        reports = self.get_queryset().filter(
            next_visit_date__lte=upcoming_date,
            next_visit_date__gte=date.today()
        )
        serializer = self.get_serializer(reports, many=True)
        return Response(serializer.data)