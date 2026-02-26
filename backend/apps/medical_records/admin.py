"""
Configuración del admin para expedientes médicos electrónicos
"""
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.utils import timezone
from django.db.models import Count
from .models import (
    MedicalRecord, Odontogram, Periodontogram, Consent, MedicalRecordAttachment
)


@admin.register(MedicalRecord)
class MedicalRecordAdmin(admin.ModelAdmin):
    list_display = [
        'patient_link', 'blood_type_badge', 'allergies_alert', 'medical_conditions_count',
        'previous_orthodontic_badge', 'records_summary', 'last_update_display'
    ]
    list_filter = [
        'blood_type', 'previous_orthodontic_treatment', 'created_at', 'updated_at'
    ]
    search_fields = [
        'patient__user__first_name', 'patient__user__last_name',
        'allergies', 'medical_conditions', 'chief_complaint'
    ]
    readonly_fields = ['created_at', 'updated_at', 'created_by']
    ordering = ('-updated_at',)
    list_per_page = 25
    
    fieldsets = (
        ('Información del Paciente', {
            'fields': ('patient', 'created_by', 'created_at', 'updated_at'),
            'classes': ('wide',)
        }),
        ('Información Médica General', {
            'fields': (
                'blood_type', 'allergies', 'current_medications', 
                'medical_conditions', 'family_history'
            ),
            'classes': ('wide',)
        }),
        ('Historia Dental y Ortodóntica', {
            'fields': (
                'previous_orthodontic_treatment', 'previous_orthodontic_details',
                'oral_hygiene_habits', 'harmful_habits'
            ),
            'classes': ('wide',)
        }),
        ('Examen Clínico Inicial', {
            'fields': ('chief_complaint', 'facial_analysis', 'intraoral_examination'),
            'classes': ('collapse',)
        })
    )
    
    # Funciones personalizadas
    def patient_link(self, obj):
        url = reverse('admin:patients_patient_change', args=[obj.patient.pk])
        return format_html(
            '<a href="{}" title="Ver perfil del paciente"><strong>{}</strong></a>',
            url, obj.patient.full_name
        )
    patient_link.short_description = 'Paciente'
    patient_link.admin_order_field = 'patient__user__last_name'
    
    def blood_type_badge(self, obj):
        if obj.blood_type:
            colors = {
                'A+': '#dc3545', 'A-': '#dc3545',
                'B+': '#007bff', 'B-': '#007bff',
                'AB+': '#6f42c1', 'AB-': '#6f42c1',
                'O+': '#28a745', 'O-': '#28a745'
            }
            color = colors.get(obj.blood_type, '#6c757d')
            return format_html(
                '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 12px; font-weight: bold;">{}</span>',
                color, obj.blood_type
            )
        return format_html('<span style="color: gray;">No especificado</span>')
    blood_type_badge.short_description = 'Tipo de Sangre'
    
    def allergies_alert(self, obj):
        if obj.allergies and obj.allergies.strip():
            return format_html(
                '<span style="background-color: #dc3545; color: white; padding: 2px 8px; border-radius: 12px;">⚠️ SÍ</span>'
            )
        return format_html('<span style="color: green;">✓ No</span>')
    allergies_alert.short_description = 'Alergias'
    
    def medical_conditions_count(self, obj):
        if obj.medical_conditions and obj.medical_conditions.strip():
            conditions = [c.strip() for c in obj.medical_conditions.split(',') if c.strip()]
            count = len(conditions)
            if count > 0:
                return format_html(
                    '<span style="background-color: #ffc107; color: black; padding: 2px 8px; border-radius: 12px;">{} condición{}</span>',
                    count, 'es' if count > 1 else ''
                )
        return format_html('<span style="color: green;">Sin condiciones</span>')
    medical_conditions_count.short_description = 'Condiciones Médicas'
    
    def previous_orthodontic_badge(self, obj):
        if obj.previous_orthodontic_treatment:
            return format_html('<span style="background-color: #17a2b8; color: white; padding: 2px 8px; border-radius: 12px;">✓ SÍ</span>')
        return format_html('<span style="color: gray;">No</span>')
    previous_orthodontic_badge.short_description = 'Ortodoncia Previa'
    
    def records_summary(self, obj):
        try:
            counts = {
                'odontograms': obj.odontograms.count(),
                'periodontograms': obj.periodontograms.count(),
                'consents': obj.consents.count(),
                'attachments': obj.attachments.count()
            }
            return format_html(
                '<div title="Odontogramas: {} | Periodontogramas: {} | Consentimientos: {} | Archivos: {}">'
                '🦷 {} | 📊 {} | 📝 {} | 📎 {}'
                '</div>',
                counts['odontograms'], counts['periodontograms'], 
                counts['consents'], counts['attachments'],
                counts['odontograms'], counts['periodontograms'], 
                counts['consents'], counts['attachments']
            )
        except:
            return 'N/A'
    records_summary.short_description = 'Registros'
    
    def last_update_display(self, obj):
        now = timezone.now()
        diff = now - obj.updated_at
        if diff.days == 0:
            return format_html('<strong style="color: green;">Hoy</strong>')
        elif diff.days == 1:
            return format_html('<strong style="color: orange;">Ayer</strong>')
        elif diff.days < 7:
            return format_html('<strong>{} días</strong>', diff.days)
        else:
            return obj.updated_at.strftime('%d/%m/%Y')
    last_update_display.short_description = 'Última Actualización'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'patient__user', 'created_by'
        ).prefetch_related(
            'odontograms', 'periodontograms', 'consents', 'attachments'
        )


@admin.register(Odontogram)
class OdontogramAdmin(admin.ModelAdmin):
    list_display = [
        'patient_link', 'date_created', 'teeth_status_summary', 
        'observations_preview', 'created_by_info'
    ]
    list_filter = ['date_created', 'created_at']
    search_fields = [
        'medical_record__patient__user__first_name',
        'medical_record__patient__user__last_name',
        'observations'
    ]
    readonly_fields = ['created_at', 'updated_at', 'created_by']
    ordering = ('-date_created',)
    
    fieldsets = (
        ('Información General', {
            'fields': ('medical_record', 'date_created', 'created_by'),
            'classes': ('wide',)
        }),
        ('Datos Dentales', {
            'fields': ('teeth_data',),
            'description': 'Datos JSON con el estado de cada diente según numeración FDI',
            'classes': ('wide',)
        }),
        ('Observaciones y Notas', {
            'fields': ('observations',),
            'classes': ('wide',)
        }),
        ('Información del Sistema', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def patient_link(self, obj):
        url = reverse('admin:patients_patient_change', args=[obj.medical_record.patient.pk])
        return format_html(
            '<a href="{}">{}</a>',
            url, obj.medical_record.patient.full_name
        )
    patient_link.short_description = 'Paciente'
    
    def teeth_status_summary(self, obj):
        if obj.teeth_data:
            healthy = sum(1 for tooth, data in obj.teeth_data.items() 
                         if data.get('status') == 'healthy')
            affected = len(obj.teeth_data) - healthy
            total = len(obj.teeth_data)
            
            return format_html(
                '<div title="Sanos: {} | Afectados: {} | Total: {}">'
                '🟢 {} | 🔴 {} | 📊 {}'
                '</div>',
                healthy, affected, total, healthy, affected, total
            )
        return 'Sin datos'
    teeth_status_summary.short_description = 'Estado Dental'
    
    def observations_preview(self, obj):
        if obj.observations and obj.observations.strip():
            preview = obj.observations[:50]
            if len(obj.observations) > 50:
                preview += '...'
            return format_html('<span title="{}">{}</span>', obj.observations, preview)
        return format_html('<span style="color: gray;">Sin observaciones</span>')
    observations_preview.short_description = 'Observaciones'
    
    def created_by_info(self, obj):
        if obj.created_by:
            return format_html(
                '<div>{}<br><small>{}</small></div>',
                obj.created_by.get_full_name(),
                obj.created_at.strftime('%d/%m/%Y')
            )
        return format_html('<span style="color: gray;">Sistema</span>')
    created_by_info.short_description = 'Creado Por'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'medical_record__patient__user', 'created_by'
        )


# @admin.register(Periodontogram)  # Comentado - ahora está en apps.periodontograms
class MedicalRecordPeriodontogramAdmin(admin.ModelAdmin):
    list_display = [
        'patient_link', 'date_created', 'created_by_info'
        # 'periodontal_status', 'mobility_summary' - campos comentados temporalmente
    ]
    list_filter = ['date_created', 'created_at']
    search_fields = [
        'medical_record__patient__user__first_name',
        'medical_record__patient__user__last_name',
        'observations'
    ]
    readonly_fields = ['created_at', 'updated_at', 'created_by']
    ordering = ('-date_created',)
    
    fieldsets = (
        ('Información General', {
            'fields': ('medical_record', 'date_created', 'created_by'),
            'classes': ('wide',)
        }),
        # ('Datos Periodontales', {
        #     'fields': ('periodontal_data',),
        #     'description': 'Datos JSON con mediciones periodontales por diente',
        #     'classes': ('wide',)
        # }),
        ('Observaciones', {
            'fields': ('observations',),
            'classes': ('wide',)
        }),
        ('Información del Sistema', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def patient_link(self, obj):
        url = reverse('admin:patients_patient_change', args=[obj.medical_record.patient.pk])
        return format_html(
            '<a href="{}">{}</a>',
            url, obj.medical_record.patient.full_name
        )
    patient_link.short_description = 'Paciente'
    
    def periodontal_status(self, obj):
        # Función completa comentada porque periodontal_data no existe
        return 'Datos no disponibles'
        # if obj.periodontal_data:
        #     healthy_count = 0
        #     mild_count = 0
        #     severe_count = 0
        #     
        #     for tooth, data in obj.periodontal_data.items():
        #         depth = max([
        #             data.get('buccal_depth', 0),
        #             data.get('lingual_depth', 0),
        #             data.get('mesial_depth', 0),
        #             data.get('distal_depth', 0)
        #         ])
        #         
        #         if depth <= 3:
        #             healthy_count += 1
        #         elif depth <= 5:
        #             mild_count += 1
        #         else:
        #             severe_count += 1
    periodontal_status.short_description = 'Estado Periodontal'
    
    def mobility_summary(self, obj):
        # Función comentada porque periodontal_data no existe
        return 'Datos no disponibles'
        # if obj.periodontal_data:
        #     mobile_teeth = sum(1 for tooth, data in obj.periodontal_data.items() 
        #                      if data.get('mobility', 0) > 0)
        #     total_teeth = len(obj.periodontal_data)
        #     
        #     if mobile_teeth > 0:
        #         return format_html(
        #             '<span style="background-color: #ffc107; color: black; padding: 2px 8px; border-radius: 12px;">'
        #             '⚠️ {} de {}'
        #             '</span>',
        #             mobile_teeth, total_teeth
        #         )
        #     return format_html('<span style="color: green;">✓ Sin movilidad</span>')
        # return 'N/A'
        #         )
        #     return format_html('<span style="color: green;">✓ Sin movilidad</span>')
        # return 'N/A'
    mobility_summary.short_description = 'Movilidad Dental'
    
    def created_by_info(self, obj):
        if obj.created_by:
            return format_html(
                '<div>{}<br><small>{}</small></div>',
                obj.created_by.get_full_name(),
                obj.created_at.strftime('%d/%m/%Y')
            )
        return format_html('<span style="color: gray;">Sistema</span>')
    created_by_info.short_description = 'Creado Por'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'medical_record__patient__user', 'created_by'
        )


@admin.register(Consent)
class ConsentAdmin(admin.ModelAdmin):
    list_display = [
        'patient_link', 'consent_type_badge', 'status_badge',
        'date_signed_display', 'witness_info'
    ]
    list_filter = ['consent_type', 'status', 'signed_date', 'created_date']
    search_fields = [
        'medical_record__patient__user__first_name',
        'medical_record__patient__user__last_name',
        'witness_name', 'witness_relationship'
    ]
    readonly_fields = ['created_date', 'signed_date', 'created_by']
    ordering = ('-signed_date',)
    
    fieldsets = (
        ('Información del Consentimiento', {
            'fields': ('medical_record', 'consent_type', 'status'),
            'classes': ('wide',)
        }),
        ('Detalles del Consentimiento', {
            'fields': ('title', 'content'),
            'classes': ('wide',)
        }),
        ('Fechas y Estado', {
            'fields': ('signed_date', 'expiry_date'),
            'classes': ('wide',)
        }),
        ('Información del Sistema', {
            'fields': ('created_by', 'created_date'),
            'classes': ('collapse',)
        })
    )
    
    def patient_link(self, obj):
        url = reverse('admin:patients_patient_change', args=[obj.medical_record.patient.pk])
        return format_html(
            '<a href="{}">{}</a>',
            url, obj.medical_record.patient.full_name
        )
    patient_link.short_description = 'Paciente'
    
    def consent_type_badge(self, obj):
        colors = {
            'treatment': '#007bff',
            'procedure': '#28a745',
            'anesthesia': '#ffc107',
            'surgery': '#dc3545',
            'orthodontic': '#6f42c1',
            'other': '#6c757d'
        }
        color = colors.get(obj.consent_type, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 12px;">{}</span>',
            color, obj.get_consent_type_display()
        )
    consent_type_badge.short_description = 'Tipo'
    
    def status_badge(self, obj):
        colors = {
            'pending': '#ffc107',
            'signed': '#28a745',
            'revoked': '#dc3545'
        }
        icons = {
            'pending': '⏳',
            'signed': '✅',
            'revoked': '❌'
        }
        color = colors.get(obj.status, '#6c757d')
        icon = icons.get(obj.status, '❓')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 12px;">{} {}</span>',
            color, icon, obj.get_status_display()
        )
    status_badge.short_description = 'Estado'
    
    def date_signed_display(self, obj):
        if obj.signed_date:
            now = timezone.now().date()
            diff = now - obj.signed_date.date()
            if diff.days == 0:
                return format_html('<strong style="color: green;">Hoy</strong>')
            elif diff.days < 7:
                return format_html('<strong>{} días atrás</strong>', diff.days)
            else:
                return obj.signed_date.strftime('%d/%m/%Y')
        return format_html('<span style="color: gray;">Pendiente</span>')
    date_signed_display.short_description = 'Fecha Firmado'
    
    def witness_info(self, obj):
        if obj.created_by:
            return format_html(
                '<div title="Creado por: {}">{}<br><small>Creado por el sistema</small></div>',
                obj.created_by.get_full_name(),
                obj.created_by.get_full_name()
            )
        return format_html('<span style="color: gray;">Sin información</span>')
    witness_info.short_description = 'Creado Por'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'medical_record__patient__user', 'created_by'
        )


@admin.register(MedicalRecordAttachment)
class MedicalRecordAttachmentAdmin(admin.ModelAdmin):
    list_display = [
        'patient_link', 'file_name_display', 'file_type_badge',
        'file_size_display', 'uploaded_by_info'
    ]
    list_filter = ['attachment_type', 'created_at']
    search_fields = [
        'medical_record__patient__user__first_name',
        'medical_record__patient__user__last_name',
        'title', 'description'
    ]
    readonly_fields = ['created_at', 'updated_at', 'created_by', 'file_size']
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Información del Archivo', {
            'fields': ('medical_record', 'file', 'title', 'attachment_type'),
            'classes': ('wide',)
        }),
        ('Detalles', {
            'fields': ('description', 'file_size'),
            'classes': ('wide',)
        }),
        ('Información del Sistema', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def patient_link(self, obj):
        url = reverse('admin:patients_patient_change', args=[obj.medical_record.patient.pk])
        return format_html(
            '<a href="{}">{}</a>',
            url, obj.medical_record.patient.full_name
        )
    patient_link.short_description = 'Paciente'
    
    def file_name_display(self, obj):
        if obj.file:
            icon = self.get_file_icon(obj.attachment_type)
            return format_html(
                '<div>{} <a href="{}" target="_blank" title="Descargar archivo">{}</a></div>',
                icon, obj.file.url, obj.title
            )
        return format_html('<span style="color: gray;">Sin archivo</span>')
    file_name_display.short_description = 'Archivo'
    
    def file_type_badge(self, obj):
        colors = {
            'radiograph': '#dc3545',
            'photograph': '#28a745',
            'model': '#6f42c1',
            'document': '#007bff',
            'lab_result': '#ffc107',
            'other': '#6c757d'
        }
        color = colors.get(obj.attachment_type, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 12px;">{}</span>',
            color, obj.get_attachment_type_display()
        )
    file_type_badge.short_description = 'Tipo'
    
    def file_size_display(self, obj):
        if obj.file_size:
            if obj.file_size < 1024:
                return f"{obj.file_size} B"
            elif obj.file_size < 1024 * 1024:
                return f"{obj.file_size / 1024:.1f} KB"
            else:
                return f"{obj.file_size / (1024 * 1024):.1f} MB"
        return "N/A"
    file_size_display.short_description = 'Tamaño'
    
    def uploaded_by_info(self, obj):
        if obj.created_by:
            return format_html(
                '<div>{}<br><small>{}</small></div>',
                obj.created_by.get_full_name(),
                obj.created_at.strftime('%d/%m/%Y %H:%M')
            )
        return format_html('<span style="color: gray;">Sistema</span>')
    uploaded_by_info.short_description = 'Subido Por'
    
    def get_file_icon(self, attachment_type):
        icons = {
            'radiograph': '🦷',
            'photograph': '�',
            'model': '�',
            'document': '📋',
            'lab_result': '🧪',
            'other': '📎'
        }
        return icons.get(attachment_type, '📎')
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'medical_record__patient__user', 'created_by'
        )