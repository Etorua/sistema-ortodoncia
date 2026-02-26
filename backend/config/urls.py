"""
DENTAL ERP - Sistema Integral de Gestión
URLs del sistema ERP tipo SAP para clínicas dentales
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Importar vistas del ERP
from apps.core.erp_views import (
    executive_dashboard,
    financial_dashboard,
    operational_dashboard,
    clinical_dashboard,
    inventory_dashboard,
    hr_dashboard,
    reports_dashboard
)

# Importar vistas web básicas (fallback)
from apps.core.web_views import (
    login_view, logout_view,
    patients_list_view, patient_detail_view, patient_create_view, 
    patient_edit_view, patient_schedule_appointment_view,
    appointments_list_view, appointment_detail_view,
    medical_records_list_view, medical_record_detail_view
)

# URLs principales del DENTAL ERP
urlpatterns = [
    # ============================================================================
    # AUTENTICACIÓN
    # ============================================================================
    path('', login_view, name='login'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    
    # ============================================================================
    # DASHBOARDS EJECUTIVOS - CORE DEL ERP
    # ============================================================================
    path('dashboard/', executive_dashboard, name='dashboard'),
    path('erp/', executive_dashboard, name='executive_dashboard'),
    path('erp/financial/', financial_dashboard, name='financial_dashboard'),
    path('erp/operational/', operational_dashboard, name='operational_dashboard'),
    path('erp/clinical/', clinical_dashboard, name='clinical_dashboard'),
    path('erp/inventory/', inventory_dashboard, name='inventory_dashboard'),
    path('erp/hr/', hr_dashboard, name='hr_dashboard'),
    path('erp/reports/', reports_dashboard, name='reports_dashboard'),
    
    # ============================================================================
    # MÓDULOS FUNCIONALES
    # ============================================================================
    
    # CRM de Pacientes
    path('patients/', patients_list_view, name='patients_list'),
    path('patients/new/', patient_create_view, name='patient_create'),
    path('patients/<uuid:patient_id>/', patient_detail_view, name='patient_detail'),
    path('patients/<uuid:patient_id>/edit/', patient_edit_view, name='patient_edit'),
    path('patients/<uuid:patient_id>/schedule/', patient_schedule_appointment_view, name='patient_schedule_appointment'),
    
    # Sistema de Citas
    path('appointments/', appointments_list_view, name='appointments_list'),
    path('appointments/<uuid:appointment_id>/', appointment_detail_view, name='appointment_detail'),
    path('doctor/agenda/',  __import__('apps.appointments.views', fromlist=['doctor_agenda_view']).doctor_agenda_view, name='doctor_agenda'),
    
    # Expedientes Médicos
    path('medical-records/', medical_records_list_view, name='medical_records_list'),
    path('medical-records/<uuid:record_id>/', medical_record_detail_view, name='medical_record_detail'),
    
    # ============================================================================
    # ADMINISTRACIÓN Y API
    # ============================================================================
    path('admin/', admin.site.urls),
    
    # API REST para integraciones
    path('api/v1/auth/', include('apps.authentication.urls')),
    path('api/v1/patients/', include('apps.patients.urls')),
    path('api/v1/appointments/', include('apps.appointments.urls')),
    path('api/v1/medical-records/', include('apps.medical_records.urls')),
    path('api/v1/periodontograms/', include('apps.periodontograms.urls')),
    path('odontograma/', include('dental_chart.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    
    # Django Debug Toolbar - Comentado temporalmente
    # try:
    #     import debug_toolbar
    #     urlpatterns = [
    #         path('__debug__/', include(debug_toolbar.urls)),
    #     ] + urlpatterns
    # except ImportError:
    #     pass

# Admin site customization
admin.site.site_header = 'Sistema de Ortodoncia'
admin.site.site_title = 'Administración'
admin.site.index_title = 'Panel de Administración'