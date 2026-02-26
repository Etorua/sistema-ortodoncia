"""
Vistas para expedientes médicos electrónicos
"""
from rest_framework import viewsets, permissions, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.db.models import Q, Prefetch, Avg, Sum
from django.db import models
from datetime import datetime, timedelta

from .models import (
    MedicalRecord, Odontogram, Periodontogram, Consent, MedicalRecordAttachment
)
from .serializers import (
    MedicalRecordSerializer, MedicalRecordListSerializer, MedicalRecordSummarySerializer,
    OdontogramSerializer, PeriodontogramSerializer,
    ConsentSerializer, ConsentListSerializer, ConsentSigningSerializer,
    MedicalRecordAttachmentSerializer
)
from apps.core.permissions import IsReceptionistOrAbove, IsDoctorOrAdmin


class MedicalRecordViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestionar expedientes médicos
    """
    queryset = MedicalRecord.objects.select_related(
        'patient__user', 'created_by'
    ).prefetch_related(
        'odontograms', 'periodontograms', 'consents', 'attachments'
    ).all()
    serializer_class = MedicalRecordSerializer
    permission_classes = [permissions.IsAuthenticated, IsReceptionistOrAbove]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = [
        'blood_type', 'previous_orthodontic_treatment', 'patient__user__is_active'
    ]
    search_fields = [
        'patient__user__first_name', 'patient__user__last_name',
        'patient__id_number', 'allergies', 'medical_conditions'
    ]
    ordering_fields = ['created_at', 'updated_at', 'patient__user__last_name']
    ordering = ['-updated_at']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return MedicalRecordListSerializer
        elif self.action == 'summary':
            return MedicalRecordSummarySerializer
        return MedicalRecordSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # Filtrar según el rol del usuario
        if user.role == 'patient':
            # Los pacientes solo ven su propio expediente
            return queryset.filter(patient__user=user)
        elif user.role in ['doctor', 'receptionist', 'admin']:
            # Doctores, recepcionistas y admins ven todos los expedientes
            return queryset
        
        return queryset.none()
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    @action(detail=True, methods=['get'])
    def summary(self, request, pk=None):
        """
        Obtiene un resumen del expediente médico
        """
        medical_record = self.get_object()
        serializer = self.get_serializer(medical_record)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def with_allergies(self, request):
        """
        Obtiene pacientes con alergias registradas
        """
        queryset = self.get_queryset().exclude(
            Q(allergies__isnull=True) | Q(allergies__exact='')
        )
        serializer = MedicalRecordListSerializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def previous_orthodontic(self, request):
        """
        Obtiene pacientes con tratamiento ortodóntico previo
        """
        queryset = self.get_queryset().filter(previous_orthodontic_treatment=True)
        serializer = MedicalRecordListSerializer(queryset, many=True)
        return Response(serializer.data)


class OdontogramViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestionar odontogramas
    """
    queryset = Odontogram.objects.select_related(
        'medical_record__patient__user', 'created_by'
    ).all()
    serializer_class = OdontogramSerializer
    permission_classes = [permissions.IsAuthenticated, IsDoctorOrAdmin]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['medical_record', 'date_created']
    ordering_fields = ['date_created', 'created_at']
    ordering = ['-date_created']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # Filtrar según el rol del usuario
        if user.role == 'patient':
            return queryset.filter(medical_record__patient__user=user)
        elif user.role in ['doctor', 'admin']:
            return queryset
        
        return queryset.none()
    
    @action(detail=True, methods=['post'])
    def update_tooth(self, request, pk=None):
        """
        Actualiza el estado de un diente específico
        """
        odontogram = self.get_object()
        tooth_number = request.data.get('tooth_number')
        tooth_status = request.data.get('status')
        notes = request.data.get('notes', '')
        
        if not tooth_number or not tooth_status:
            return Response(
                {'error': 'Se requieren tooth_number y status'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validar número de diente
        valid_tooth_numbers = []
        for quadrant in [1, 2, 3, 4]:
            for tooth in range(1, 9):
                valid_tooth_numbers.append(f"{quadrant}{tooth}")
        
        if tooth_number not in valid_tooth_numbers:
            return Response(
                {'error': 'Número de diente inválido'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validar estado del diente
        valid_statuses = [choice[0] for choice in Odontogram.TOOTH_STATUS_CHOICES]
        if tooth_status not in valid_statuses:
            return Response(
                {'error': 'Estado de diente inválido'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Actualizar el diente
        odontogram.set_tooth_status(tooth_number, tooth_status, notes)
        odontogram.save()
        
        serializer = self.get_serializer(odontogram)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def tooth_status(self, request, pk=None):
        """
        Obtiene el estado de un diente específico
        """
        odontogram = self.get_object()
        tooth_number = request.query_params.get('tooth_number')
        
        if not tooth_number:
            return Response(
                {'error': 'Se requiere el parámetro tooth_number'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        tooth_data = odontogram.get_tooth_status(tooth_number)
        return Response({
            'tooth_number': tooth_number,
            'data': tooth_data
        })


class PeriodontogramViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestionar periodontogramas
    """
    queryset = Periodontogram.objects.select_related(
        'medical_record__patient__user', 'created_by'
    ).all()
    serializer_class = PeriodontogramSerializer
    permission_classes = [permissions.IsAuthenticated, IsDoctorOrAdmin]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['medical_record', 'date_created', 'overall_gingival_condition']
    ordering_fields = ['date_created', 'created_at', 'plaque_index', 'gingival_index']
    ordering = ['-date_created']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # Filtrar según el rol del usuario
        if user.role == 'patient':
            return queryset.filter(medical_record__patient__user=user)
        elif user.role in ['doctor', 'admin']:
            return queryset
        
        return queryset.none()
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        Obtiene estadísticas de salud periodontal
        """
        queryset = self.get_queryset()
        
        # Estadísticas generales
        total = queryset.count()
        if total == 0:
            return Response({'message': 'No hay datos disponibles'})
        
        # Distribución por condición gingival
        gingival_stats = {}
        for condition, display in Periodontogram.GINGIVAL_CONDITION_CHOICES:
            count = queryset.filter(overall_gingival_condition=condition).count()
            gingival_stats[condition] = {
                'count': count,
                'percentage': round((count / total) * 100, 2),
                'display': display
            }
        
        # Promedios de índices
        averages = queryset.aggregate(
            avg_plaque=Avg('plaque_index'),
            avg_gingival=Avg('gingival_index')
        )
        
        return Response({
            'total_records': total,
            'gingival_condition_distribution': gingival_stats,
            'average_indices': {
                'plaque_index': round(averages['avg_plaque'] or 0, 2),
                'gingival_index': round(averages['avg_gingival'] or 0, 2)
            }
        })


class ConsentViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestionar consentimientos informados
    """
    queryset = Consent.objects.select_related(
        'medical_record__patient__user', 'created_by', 'signed_by'
    ).all()
    serializer_class = ConsentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['consent_type', 'status', 'medical_record']
    search_fields = [
        'title', 'content', 'medical_record__patient__user__first_name',
        'medical_record__patient__user__last_name'
    ]
    ordering_fields = ['created_date', 'signed_date', 'expiry_date']
    ordering = ['-created_date']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return ConsentListSerializer
        elif self.action == 'sign':
            return ConsentSigningSerializer
        return ConsentSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # Filtrar según el rol del usuario
        if user.role == 'patient':
            return queryset.filter(medical_record__patient__user=user)
        elif user.role in ['doctor', 'receptionist', 'admin']:
            return queryset
        
        return queryset.none()
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    @action(detail=True, methods=['post'])
    def sign(self, request, pk=None):
        """
        Firma un consentimiento
        """
        consent = self.get_object()
        
        if not consent.can_be_signed():
            return Response(
                {'error': 'Este consentimiento no puede ser firmado'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = self.get_serializer(consent, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(ConsentSerializer(consent).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def pending(self, request):
        """
        Obtiene consentimientos pendientes de firma
        """
        queryset = self.get_queryset().filter(status='pending')
        serializer = ConsentListSerializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def expiring_soon(self, request):
        """
        Obtiene consentimientos que expiran pronto (próximos 7 días)
        """
        next_week = timezone.now() + timedelta(days=7)
        queryset = self.get_queryset().filter(
            status='pending',
            expiry_date__lte=next_week,
            expiry_date__gt=timezone.now()
        )
        serializer = ConsentListSerializer(queryset, many=True)
        return Response(serializer.data)


class MedicalRecordAttachmentViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestionar archivos adjuntos del expediente médico
    """
    queryset = MedicalRecordAttachment.objects.select_related(
        'medical_record__patient__user', 'created_by'
    ).all()
    serializer_class = MedicalRecordAttachmentSerializer
    permission_classes = [permissions.IsAuthenticated, IsReceptionistOrAbove]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['attachment_type', 'medical_record', 'mime_type']
    search_fields = [
        'title', 'description', 'medical_record__patient__user__first_name',
        'medical_record__patient__user__last_name'
    ]
    ordering_fields = ['created_at', 'date_taken', 'file_size']
    ordering = ['-created_at']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # Filtrar según el rol del usuario
        if user.role == 'patient':
            return queryset.filter(medical_record__patient__user=user)
        elif user.role in ['doctor', 'receptionist', 'admin']:
            return queryset
        
        return queryset.none()
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    @action(detail=False, methods=['get'])
    def by_type(self, request):
        """
        Obtiene archivos agrupados por tipo
        """
        attachment_type = request.query_params.get('type')
        if not attachment_type:
            return Response(
                {'error': 'Se requiere el parámetro type'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.get_queryset().filter(attachment_type=attachment_type)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        Obtiene estadísticas de archivos adjuntos
        """
        queryset = self.get_queryset()
        
        # Estadísticas por tipo
        type_stats = {}
        for attachment_type, display in MedicalRecordAttachment.ATTACHMENT_TYPES:
            count = queryset.filter(attachment_type=attachment_type).count()
            total_size = queryset.filter(attachment_type=attachment_type).aggregate(
                total=Sum('file_size')
            )['total'] or 0
            
            type_stats[attachment_type] = {
                'count': count,
                'display': display,
                'total_size_mb': round(total_size / (1024 * 1024), 2) if total_size > 0 else 0
            }
        
        # Totales generales
        total_files = queryset.count()
        total_size = queryset.aggregate(total=Sum('file_size'))['total'] or 0
        
        return Response({
            'total_files': total_files,
            'total_size_mb': round(total_size / (1024 * 1024), 2) if total_size > 0 else 0,
            'by_type': type_stats
        })