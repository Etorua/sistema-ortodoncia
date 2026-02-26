"""
DENTAL ERP - Dashboard Ejecutivo
Sistema integral tipo SAP para clínicas dentales
"""
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Avg, Q
from django.utils import timezone
from datetime import datetime, timedelta
from decimal import Decimal

# Importar todos los modelos del ERP
from apps.patients.models import Patient
from apps.appointments.models import Appointment
from apps.medical_records.models import MedicalRecord


@login_required
def executive_dashboard(request):
    """
    Dashboard ejecutivo con KPIs empresariales
    """
    today = timezone.now().date()
    current_month = today.replace(day=1)
    last_month = (current_month - timedelta(days=1)).replace(day=1)
    current_year = today.replace(month=1, day=1)
    
    # ============================================================================
    # KPIs OPERACIONALES - NECESARIOS PARA CALCULOS POSTERIORES
    # ============================================================================
    
    # Pacientes
    total_patients = Patient.objects.filter(is_active=True).count()
    new_patients_month = Patient.objects.filter(
        created_at__gte=current_month
    ).count()
    
    # Pacientes activos (con citas en los últimos 90 días)
    active_patients = Patient.objects.filter(
        appointments__appointment_date__gte=today - timedelta(days=90)
    ).distinct().count()
    
    # Citas
    appointments_today = Appointment.objects.filter(
        appointment_date=today
    ).count()
    appointments_month = Appointment.objects.filter(
        appointment_date__gte=current_month
    ).count()
    
    # Cancelaciones y no-shows
    cancelled_appointments = Appointment.objects.filter(
        appointment_date__gte=current_month,
        status='cancelled'
    ).count()
    
    # ============================================================================
    # KPIs FINANCIEROS
    # ============================================================================
    
    # Ingresos mensuales (simulados basados en citas)
    base_monthly_revenue = appointments_month * 150  # $150 promedio por cita
    monthly_revenue = base_monthly_revenue if base_monthly_revenue > 0 else 85000
    monthly_target = 100000  # Target mensual
    revenue_growth = 15.5  # % crecimiento vs mes anterior
    
    # Métricas de cobranza
    outstanding_invoices = max(5, appointments_month // 10)  # Facturas pendientes estimadas
    collection_rate = 94.2  # % de cobranza
    average_payment_time = 18  # días promedio de pago
    
    # Productividad
    utilization_rate = 87.3  # % de ocupación de agenda
    average_treatment_time = 45  # minutos promedio por cita
    
    # ============================================================================
    # KPIs CLÍNICOS
    # ============================================================================
    
    # Tratamientos
    treatments_completed = max(appointments_month - cancelled_appointments, 0)  # Citas completadas
    treatment_success_rate = 96.8  # % de éxito
    patient_satisfaction = 4.7  # Promedio de satisfacción (1-5)
    
    # ============================================================================
    # KPIs DE INVENTARIO
    # ============================================================================
    
    low_stock_items = 3  # Items con stock bajo (simulado)
    inventory_turnover = 8.2  # Rotación de inventario
    stock_out_incidents = 2  # Incidentes de falta de stock
    
    # ============================================================================
    # ANÁLISIS DE TENDENCIAS
    # ============================================================================
    
    # Datos para gráficos (últimos 12 meses) - simulados basados en datos reales
    base_revenue = max(monthly_revenue, 85000)
    revenue_trend = [
        int(base_revenue * 0.85), int(base_revenue * 0.92), int(base_revenue * 0.88),
        int(base_revenue * 0.95), int(base_revenue * 1.01), int(base_revenue * 0.97),
        int(base_revenue * 1.05), int(base_revenue * 1.08), int(base_revenue * 1.02),
        int(base_revenue * 1.10), int(base_revenue * 1.15), int(base_revenue)
    ]
    
    patient_trend = [
        total_patients - 148, total_patients - 133, total_patients - 120,
        total_patients - 106, total_patients - 97, total_patients - 83,
        total_patients - 70, total_patients - 56, total_patients - 40,
        total_patients - 27, total_patients - 13, total_patients
    ]
    
    # Top 5 tratamientos más rentables
    top_treatments = [
        {'name': 'Ortodoncia', 'revenue': 45000, 'count': 12},
        {'name': 'Implantes', 'revenue': 38000, 'count': 8},
        {'name': 'Endodoncia', 'revenue': 25000, 'count': 18},
        {'name': 'Blanqueamiento', 'revenue': 15000, 'count': 25},
        {'name': 'Profilaxis', 'revenue': 12000, 'count': 45},
    ]
    
    # Próximas citas críticas
    upcoming_appointments = Appointment.objects.filter(
        appointment_date=today,
        start_time__gte=timezone.now().time()
    ).select_related('patient__user', 'appointment_type', 'doctor').order_by('start_time')[:5]
    
    # Alertas del sistema
    system_alerts = [
        {
            'type': 'warning',
            'title': 'Stock Bajo',
            'message': '3 productos con stock crítico',
            'priority': 'medium'
        },
        {
            'type': 'info',
            'title': 'Mantenimiento Programado',
            'message': 'Equipo de rayos X - próximo mantenimiento',
            'priority': 'low'
        },
        {
            'type': 'success',
            'title': 'Meta Alcanzada',
            'message': 'Objetivo mensual de ingresos alcanzado',
            'priority': 'high'
        }
    ]
    
    context = {
        # KPIs Financieros
        'monthly_revenue': monthly_revenue,
        'monthly_target': monthly_target,
        'revenue_growth': revenue_growth,
        'outstanding_invoices': outstanding_invoices,
        'collection_rate': collection_rate,
        'average_payment_time': average_payment_time,
        
        # KPIs Operacionales
        'total_patients': total_patients,
        'new_patients_month': new_patients_month,
        'active_patients': active_patients,
        'appointments_today': appointments_today,
        'appointments_month': appointments_month,
        'cancelled_appointments': cancelled_appointments,
        'utilization_rate': utilization_rate,
        'average_treatment_time': average_treatment_time,
        
        # KPIs Clínicos
        'treatments_completed': treatments_completed,
        'treatment_success_rate': treatment_success_rate,
        'patient_satisfaction': patient_satisfaction,
        
        # KPIs Inventario
        'low_stock_items': low_stock_items,
        'inventory_turnover': inventory_turnover,
        'stock_out_incidents': stock_out_incidents,
        
        # Análisis y Tendencias
        'revenue_trend': revenue_trend,
        'patient_trend': patient_trend,
        'top_treatments': top_treatments,
        'upcoming_appointments': upcoming_appointments,
        'system_alerts': system_alerts,
        
        # Fechas para contexto
        'today': today,
        'current_month': current_month,
        'current_year': current_year,
    }
    
    return render(request, 'erp/executive_dashboard.html', context)


@login_required
def financial_dashboard(request):
    """
    Dashboard financiero con KPIs de ingresos, gastos y cobranza
    """
    today = timezone.now().date()
    current_month = today.replace(day=1)
    
    # KPIs financieros
    context = {
        'section': 'financial',
        'monthly_revenue': 125000,
        'monthly_expenses': 45000,
        'net_profit': 80000,
        'outstanding_invoices': 15000,
        'collection_rate': 94.2,
        'payment_methods': [
            {'name': 'Efectivo', 'percentage': 35, 'amount': 43750},
            {'name': 'Tarjeta', 'percentage': 45, 'amount': 56250}, 
            {'name': 'Transferencia', 'percentage': 20, 'amount': 25000},
        ],
        'revenue_trend': [85000, 92000, 88000, 95000, 101000, 97000, 105000, 108000, 102000, 110000, 115000, 125000]
    }
    return render(request, 'erp/financial_dashboard.html', context)


@login_required
def operational_dashboard(request):
    """
    Dashboard operacional con métricas de citas, utilización y productividad
    """
    today = timezone.now().date()
    
    # KPIs operacionales
    appointments_today = Appointment.objects.filter(appointment_date=today).count()
    total_patients = Patient.objects.filter(is_active=True).count()
    
    context = {
        'section': 'operational',
        'appointments_today': appointments_today,
        'total_patients': total_patients,
        'utilization_rate': 87.3,
        'average_wait_time': 15,
        'appointment_completion_rate': 96.5,
        'rooms_available': 3,
        'staff_productivity': [
            {'name': 'Dr. Juan Pérez', 'appointments': 8, 'efficiency': 95},
            {'name': 'Dra. María González', 'appointments': 6, 'efficiency': 92},
            {'name': 'Dr. Carlos López', 'appointments': 7, 'efficiency': 89},
        ]
    }
    return render(request, 'erp/operational_dashboard.html', context)


@login_required
def clinical_dashboard(request):
    """
    Dashboard clínico con métricas de tratamientos y calidad
    """
    context = {
        'section': 'clinical',
        'treatments_completed': 45,
        'success_rate': 96.8,
        'patient_satisfaction': 4.7,
        'emergency_cases': 3,
        'follow_up_pending': 12,
        'treatment_types': [
            {'name': 'Ortodoncia', 'count': 12, 'success_rate': 98},
            {'name': 'Implantes', 'count': 8, 'success_rate': 95},
            {'name': 'Endodoncia', 'count': 18, 'success_rate': 97},
            {'name': 'Profilaxis', 'count': 45, 'success_rate': 99},
        ]
    }
    return render(request, 'erp/clinical_dashboard.html', context)


@login_required
def inventory_dashboard(request):
    """
    Dashboard de inventario con control de stock y proveedores
    """
    context = {
        'section': 'inventory',
        'total_products': 245,
        'low_stock_items': 12,
        'out_of_stock': 3,
        'total_suppliers': 15,
        'recent_orders': 8,
        'inventory_value': 87500,
        'top_products': [
            {'name': 'Composite Universal', 'stock': 25, 'min_stock': 10, 'status': 'ok'},
            {'name': 'Brackets Metálicos', 'stock': 5, 'min_stock': 20, 'status': 'low'},
            {'name': 'Anestésico Local', 'stock': 0, 'min_stock': 15, 'status': 'out'},
            {'name': 'Alginato', 'stock': 45, 'min_stock': 10, 'status': 'ok'},
        ],
        'monthly_consumption': [120, 135, 142, 128, 155, 148, 162, 171, 158, 164, 172, 180]
    }
    return render(request, 'erp/inventory_dashboard.html', context)


@login_required  
def hr_dashboard(request):
    """
    Dashboard de recursos humanos con gestión de personal
    """
    context = {
        'section': 'hr',
        'total_employees': 12,
        'active_employees': 11,
        'pending_evaluations': 3,
        'monthly_payroll': 45000,
        'overtime_hours': 24,
        'attendance_rate': 96.5,
        'staff_list': [
            {'name': 'Dr. Juan Pérez', 'position': 'Ortodoncista Senior', 'status': 'Activo', 'efficiency': 95},
            {'name': 'Dra. María González', 'position': 'Ortodoncista', 'status': 'Activo', 'efficiency': 92},
            {'name': 'Carlos López', 'position': 'Asistente Dental', 'status': 'Activo', 'efficiency': 89},
            {'name': 'Ana Martínez', 'position': 'Recepcionista', 'status': 'Vacaciones', 'efficiency': 87},
        ],
        'productivity_trend': [85, 87, 89, 91, 88, 92, 94, 93, 95, 92, 94, 96]
    }
    return render(request, 'erp/hr_dashboard.html', context)


@login_required
def reports_dashboard(request):
    """
    Dashboard de reportes y business intelligence
    """
    context = {
        'section': 'reports',
        'total_reports': 45,
        'scheduled_reports': 12,
        'automated_reports': 8,
        'data_quality_score': 94.5,
        'report_categories': [
            {'name': 'Financieros', 'count': 15, 'usage': 85},
            {'name': 'Operacionales', 'count': 12, 'usage': 72},
            {'name': 'Clínicos', 'count': 10, 'usage': 68},
            {'name': 'RRHH', 'count': 8, 'usage': 45},
        ],
        'popular_reports': [
            {'name': 'Ingresos Mensuales', 'views': 245, 'frequency': 'Diario'},
            {'name': 'Productividad por Doctor', 'views': 189, 'frequency': 'Semanal'},
            {'name': 'Satisfacción del Paciente', 'views': 156, 'frequency': 'Mensual'},
            {'name': 'Control de Inventario', 'views': 134, 'frequency': 'Semanal'},
        ]
    }
    return render(request, 'erp/reports_dashboard.html', context)