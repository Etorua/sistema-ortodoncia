from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.db.models import Count
from .models import Patient


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = [
        'full_name_link', 'contact_info', 'age_display', 'gender_badge', 
        'insurance_info', 'appointments_count', 'status_badge', 'last_visit'
    ]
    list_filter = [
        'is_active', 'user__gender', 'created_at', 'insurance_provider'
    ]
    search_fields = [
        'user__first_name', 'user__last_name', 'user__email', 
        'user__phone', 'user__mobile', 'insurance_number'
    ]
    readonly_fields = ['created_at', 'updated_at', 'full_name', 'age']
    ordering = ('-created_at',)
    list_per_page = 25
    
    # Acciones personalizadas
    actions = ['activate_patients', 'deactivate_patients', 'export_patient_data']
    
    fieldsets = (
        ('Información Personal', {
            'fields': ('user', 'full_name', 'age'),
            'classes': ('wide',)
        }),
        ('Información Médica', {
            'fields': ('medical_history', 'allergies', 'current_medications'),
            'classes': ('wide',)
        }),
        ('Información de Referencia', {
            'fields': ('referred_by',),
            'classes': ('collapse',)
        }),
        ('Seguro Médico', {
            'fields': ('insurance_provider', 'insurance_number'),
            'classes': ('wide',)
        }),
        ('Notas y Estado', {
            'fields': ('notes', 'is_active'),
            'classes': ('wide',)
        }),
        ('Información del Sistema', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    # Funciones personalizadas para mostrar información
    def full_name_link(self, obj):
        url = reverse('admin:patients_patient_change', args=[obj.pk])
        return format_html('<a href="{}">{}</a>', url, obj.full_name)
    full_name_link.short_description = 'Nombre Completo'
    full_name_link.admin_order_field = 'user__first_name'
    
    def contact_info(self, obj):
        email = obj.user.email
        phone = obj.user.phone or obj.user.mobile or 'N/A'
        return format_html(
            '<div><strong>📧</strong> {}<br><strong>📱</strong> {}</div>',
            email, phone
        )
    contact_info.short_description = 'Contacto'
    
    def age_display(self, obj):
        age = obj.age
        if age:
            return f"{age} años"
        return 'N/A'
    age_display.short_description = 'Edad'
    
    def gender_badge(self, obj):
        if obj.user.gender:
            colors = {'M': '#007bff', 'F': '#e83e8c', 'O': '#6c757d'}
            gender_map = {'M': 'Masculino', 'F': 'Femenino', 'O': 'Otro'}
            color = colors.get(obj.user.gender, '#6c757d')
            text = gender_map.get(obj.user.gender, obj.user.gender)
            return format_html(
                '<span style="background-color: {}; color: white; padding: 2px 6px; border-radius: 8px; font-size: 11px;">{}</span>',
                color, text
            )
        return 'N/A'
    gender_badge.short_description = 'Género'
    
    def insurance_info(self, obj):
        if obj.insurance_provider:
            return format_html(
                '<div><strong>{}</strong><br><small>{}</small></div>',
                obj.insurance_provider,
                obj.insurance_number or 'Sin número'
            )
        return 'Sin seguro'
    insurance_info.short_description = 'Seguro'
    
    def appointments_count(self, obj):
        # Necesitamos importar el modelo Appointment
        try:
            from apps.appointments.models import Appointment
            total = Appointment.objects.filter(patient=obj).count()
            completed = Appointment.objects.filter(patient=obj, status='completed').count()
            return format_html(
                '<span title="Total: {} | Completadas: {}">{} / {}</span>',
                total, completed, completed, total
            )
        except:
            return 'N/A'
    appointments_count.short_description = 'Citas (C/T)'
    
    def status_badge(self, obj):
        if obj.is_active:
            return format_html('<span style="color: green; font-weight: bold;">✓ Activo</span>')
        return format_html('<span style="color: red; font-weight: bold;">✗ Inactivo</span>')
    status_badge.short_description = 'Estado'
    status_badge.admin_order_field = 'is_active'
    
    def last_visit(self, obj):
        try:
            from apps.appointments.models import Appointment
            last_appointment = Appointment.objects.filter(
                patient=obj, status='completed'
            ).order_by('-appointment_date').first()
            
            if last_appointment:
                return last_appointment.appointment_date.strftime('%d/%m/%Y')
            return 'Sin visitas'
        except:
            return 'N/A'
    last_visit.short_description = 'Última Visita'
    
    # Acciones personalizadas
    def activate_patients(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} pacientes activados.')
    activate_patients.short_description = "Activar pacientes seleccionados"
    
    def deactivate_patients(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} pacientes desactivados.')
    deactivate_patients.short_description = "Desactivar pacientes seleccionados"