from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.db.models import Avg, Count, Q
from .models import Periodontogram, PeriodontogramTemplate, PeriodontogramReport


@admin.register(Periodontogram)
class PeriodontogramAdmin(admin.ModelAdmin):
    list_display = [
        'patient_info', 'tooth_display', 'surface', 'probing_depth', 
        'attachment_level', 'periodontal_status_badge', 'bleeding_indicator',
        'mobility_badge', 'exam_date'
    ]
    list_filter = [
        'exam_date', 'tooth_number', 'surface', 'bleeding_on_probing',
        'suppuration', 'mobility', 'plaque_index'
    ]
    search_fields = [
        'patient__first_name', 'patient__last_name', 'patient__email',
        'notes'
    ]
    date_hierarchy = 'exam_date'
    ordering = ['-exam_date', 'patient__last_name', 'tooth_number']
    
    fieldsets = (
        ('Información del Paciente', {
            'fields': ('patient', 'exam_date')
        }),
        ('Ubicación Dental', {
            'fields': ('tooth_number', 'surface')
        }),
        ('Mediciones Periodontales', {
            'fields': ('probing_depth', 'attachment_level', 'gingival_margin'),
            'classes': ('wide',)
        }),
        ('Indicadores Clínicos', {
            'fields': ('bleeding_on_probing', 'suppuration', 'plaque_index', 'mobility'),
            'classes': ('wide',)
        }),
        ('Observaciones', {
            'fields': ('notes',),
            'classes': ('collapse',)
        })
    )
    
    def patient_info(self, obj):
        """Información del paciente con enlace"""
        url = reverse('admin:patients_patient_change', args=[obj.patient.pk])
        return format_html(
            '<a href="{}" title="Ver paciente">{}</a><br><small style="color: #666;">{}</small>',
            url,
            obj.patient.full_name,
            obj.patient.email
        )
    patient_info.short_description = 'Paciente'
    patient_info.admin_order_field = 'patient__last_name'
    
    def tooth_display(self, obj):
        """Muestra el número de diente con información adicional"""
        return format_html(
            '<strong>{}</strong><br><small style="color: #666;">{}</small>',
            obj.tooth_number,
            obj.get_tooth_number_display().split('(')[0].strip()
        )
    tooth_display.short_description = 'Diente'
    tooth_display.admin_order_field = 'tooth_number'
    
    def periodontal_status_badge(self, obj):
        """Badge con el estado periodontal"""
        status = obj.periodontal_status
        colors = {
            'Saludable': '#28a745',
            'Gingivitis': '#ffc107',
            'Periodontitis leve': '#fd7e14',
            'Periodontitis moderada': '#dc3545',
            'Periodontitis severa': '#6f42c1'
        }
        color = colors.get(status, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; '
            'border-radius: 12px; font-size: 11px; font-weight: bold;">{}</span>',
            color, status
        )
    periodontal_status_badge.short_description = 'Estado Periodontal'
    
    def bleeding_indicator(self, obj):
        """Indicador visual de sangrado"""
        if obj.bleeding_on_probing:
            return format_html(
                '<span style="color: #dc3545; font-weight: bold;" title="Sangrado al sondaje">🩸</span>'
            )
        return format_html(
            '<span style="color: #28a745;" title="Sin sangrado">✓</span>'
        )
    bleeding_indicator.short_description = 'Sangrado'
    
    def mobility_badge(self, obj):
        """Badge para movilidad dental"""
        mobility_colors = {
            0: '#28a745',  # Verde para sin movilidad
            1: '#ffc107',  # Amarillo para leve
            2: '#fd7e14',  # Naranja para moderada
            3: '#dc3545'   # Rojo para severa
        }
        color = mobility_colors.get(obj.mobility, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 6px; '
            'border-radius: 10px; font-size: 10px; font-weight: bold;">{}</span>',
            color, obj.get_mobility_display()
        )
    mobility_badge.short_description = 'Movilidad'
    
    actions = ['generate_report', 'mark_for_followup']
    
    def generate_report(self, request, queryset):
        """Acción para generar reporte"""
        selected = queryset.count()
        self.message_user(request, f'Generando reporte para {selected} mediciones periodontales.')
    generate_report.short_description = 'Generar reporte de mediciones seleccionadas'
    
    def mark_for_followup(self, request, queryset):
        """Marcar para seguimiento"""
        count = queryset.filter(probing_depth__gte=5).count()
        self.message_user(request, f'{count} mediciones marcadas para seguimiento periodontal.')
    mark_for_followup.short_description = 'Marcar para seguimiento periodontal'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('patient')


@admin.register(PeriodontogramTemplate)
class PeriodontogramTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'description_preview', 'is_default_badge', 'created_at']
    list_filter = ['is_default', 'created_at']
    search_fields = ['name', 'description']
    ordering = ['name']
    
    fieldsets = (
        ('Información de la Plantilla', {
            'fields': ('name', 'description', 'is_default')
        }),
    )
    
    def description_preview(self, obj):
        """Vista previa de la descripción"""
        if obj.description:
            preview = obj.description[:50] + '...' if len(obj.description) > 50 else obj.description
            return format_html('<span title="{}">{}</span>', obj.description, preview)
        return '-'
    description_preview.short_description = 'Descripción'
    
    def is_default_badge(self, obj):
        """Badge para plantilla por defecto"""
        if obj.is_default:
            return format_html(
                '<span style="background-color: #007bff; color: white; padding: 2px 8px; '
                'border-radius: 12px; font-size: 11px; font-weight: bold;">Por Defecto</span>'
            )
        return '-'
    is_default_badge.short_description = 'Estado'


@admin.register(PeriodontogramReport)
class PeriodontogramReportAdmin(admin.ModelAdmin):
    list_display = [
        'patient_info', 'exam_date', 'total_teeth_examined', 
        'health_summary', 'bleeding_percentage_badge', 'plaque_percentage_badge',
        'next_visit_indicator'
    ]
    list_filter = ['exam_date', 'total_teeth_examined']
    search_fields = ['patient__first_name', 'patient__last_name', 'treatment_recommendations']
    date_hierarchy = 'exam_date'
    ordering = ['-exam_date']
    
    fieldsets = (
        ('Información del Examen', {
            'fields': ('patient', 'exam_date', 'total_teeth_examined')
        }),
        ('Resultados del Análisis', {
            'fields': (
                'healthy_sites', 'gingivitis_sites', 'periodontitis_sites',
                'average_probing_depth', 'bleeding_percentage', 'plaque_percentage'
            ),
            'classes': ('wide',)
        }),
        ('Tratamiento y Seguimiento', {
            'fields': ('treatment_recommendations', 'next_visit_date'),
            'classes': ('wide',)
        })
    )
    
    readonly_fields = ['created_at']
    
    def patient_info(self, obj):
        """Información del paciente con enlace"""
        url = reverse('admin:patients_patient_change', args=[obj.patient.pk])
        return format_html(
            '<a href="{}" title="Ver paciente">{}</a>',
            url,
            obj.patient.full_name
        )
    patient_info.short_description = 'Paciente'
    patient_info.admin_order_field = 'patient__last_name'
    
    def health_summary(self, obj):
        """Resumen visual del estado de salud"""
        total_sites = obj.healthy_sites + obj.gingivitis_sites + obj.periodontitis_sites
        if total_sites == 0:
            return '-'
        
        healthy_pct = (obj.healthy_sites / total_sites) * 100
        gingivitis_pct = (obj.gingivitis_sites / total_sites) * 100
        periodontitis_pct = (obj.periodontitis_sites / total_sites) * 100
        
        return format_html(
            '<div style="display: flex; gap: 4px;">'
            '<div style="background: #28a745; width: {}px; height: 20px; border-radius: 2px;" title="Saludables: {:.1f}%"></div>'
            '<div style="background: #ffc107; width: {}px; height: 20px; border-radius: 2px;" title="Gingivitis: {:.1f}%"></div>'
            '<div style="background: #dc3545; width: {}px; height: 20px; border-radius: 2px;" title="Periodontitis: {:.1f}%"></div>'
            '</div>',
            healthy_pct, healthy_pct,
            gingivitis_pct, gingivitis_pct,
            periodontitis_pct, periodontitis_pct
        )
    health_summary.short_description = 'Estado General'
    
    def bleeding_percentage_badge(self, obj):
        """Badge para porcentaje de sangrado"""
        percentage = float(obj.bleeding_percentage)
        if percentage <= 10:
            color = '#28a745'  # Verde
        elif percentage <= 25:
            color = '#ffc107'  # Amarillo
        else:
            color = '#dc3545'  # Rojo
            
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; '
            'border-radius: 12px; font-size: 11px; font-weight: bold;">{:.1f}%</span>',
            color, percentage
        )
    bleeding_percentage_badge.short_description = '% Sangrado'
    
    def plaque_percentage_badge(self, obj):
        """Badge para porcentaje de placa"""
        percentage = float(obj.plaque_percentage)
        if percentage <= 20:
            color = '#28a745'  # Verde
        elif percentage <= 50:
            color = '#ffc107'  # Amarillo
        else:
            color = '#dc3545'  # Rojo
            
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; '
            'border-radius: 12px; font-size: 11px; font-weight: bold;">{:.1f}%</span>',
            color, percentage
        )
    plaque_percentage_badge.short_description = '% Placa'
    
    def next_visit_indicator(self, obj):
        """Indicador de próxima visita"""
        if obj.next_visit_date:
            from datetime import date
            days_until = (obj.next_visit_date - date.today()).days
            if days_until < 0:
                color = '#dc3545'
                icon = '⚠️'
                status = 'Vencida'
            elif days_until <= 7:
                color = '#ffc107'
                icon = '📅'
                status = f'En {days_until} días'
            else:
                color = '#28a745'
                icon = '📅'
                status = f'En {days_until} días'
                
            return format_html(
                '<span style="color: {};" title="Próxima cita: {}">{} {}</span>',
                color, obj.next_visit_date, icon, status
            )
        return '-'
    next_visit_indicator.short_description = 'Próxima Cita'
    
    actions = ['schedule_followup', 'generate_treatment_plan']
    
    def schedule_followup(self, request, queryset):
        """Programar seguimiento"""
        count = queryset.count()
        self.message_user(request, f'Programando seguimiento para {count} reportes.')
    schedule_followup.short_description = 'Programar seguimiento'
    
    def generate_treatment_plan(self, request, queryset):
        """Generar plan de tratamiento"""
        count = queryset.count()
        self.message_user(request, f'Generando plan de tratamiento para {count} reportes.')
    generate_treatment_plan.short_description = 'Generar plan de tratamiento'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('patient')