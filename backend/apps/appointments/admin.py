"""
Configuración del admin para la aplicación de citas
"""
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.db.models import Count, Q
from django.utils import timezone
from .models import Appointment, AppointmentType, Room, AppointmentReminder


@admin.register(AppointmentType)
class AppointmentTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'duration_display', 'color_preview', 'requires_preparation_badge', 'appointments_count', 'is_active_badge']
    list_filter = ['is_active', 'requires_preparation', 'duration']
    search_fields = ['name', 'description']
    ordering = ['name']
    
    def duration_display(self, obj):
        hours = obj.duration // 60
        minutes = obj.duration % 60
        if hours > 0:
            return f"{hours}h {minutes}min" if minutes > 0 else f"{hours}h"
        return f"{minutes}min"
    duration_display.short_description = 'Duración'
    duration_display.admin_order_field = 'duration'
    
    def color_preview(self, obj):
        if obj.color:
            return format_html(
                '<span style="background-color: {}; padding: 4px 12px; border-radius: 12px; color: white; font-weight: bold;">{}</span>',
                obj.color,
                obj.color
            )
        return '-'
    color_preview.short_description = 'Color'
    
    def requires_preparation_badge(self, obj):
        if obj.requires_preparation:
            return format_html('<span style="color: orange;">⚠️ Sí</span>')
        return format_html('<span style="color: green;">✓ No</span>')
    requires_preparation_badge.short_description = 'Preparación'
    
    def appointments_count(self, obj):
        count = obj.appointments.count()
        return format_html('<strong>{}</strong>', count)
    appointments_count.short_description = 'Citas'
    
    def is_active_badge(self, obj):
        if obj.is_active:
            return format_html('<span style="color: green;">✓ Activo</span>')
        return format_html('<span style="color: red;">✗ Inactivo</span>')
    is_active_badge.short_description = 'Estado'


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['name', 'capacity_badge', 'equipment_list', 'appointments_today', 'is_active_badge']
    list_filter = ['is_active', 'capacity']
    search_fields = ['name', 'description']
    ordering = ['name']
    
    def capacity_badge(self, obj):
        color = '#28a745' if obj.capacity >= 2 else '#ffc107'
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 8px;">{} personas</span>',
            color, obj.capacity
        )
    capacity_badge.short_description = 'Capacidad'
    
    def equipment_list(self, obj):
        if obj.equipment:
            equipment_items = obj.equipment[:3]  # Mostrar solo los primeros 3
            total = len(obj.equipment)
            display = ', '.join(equipment_items)
            if total > 3:
                display += f' (+{total-3} más)'
            return display
        return 'Sin equipos'
    equipment_list.short_description = 'Equipos'
    
    def appointments_today(self, obj):
        today = timezone.now().date()
        count = obj.appointments.filter(appointment_date=today).count()
        return format_html('<strong>{}</strong> hoy', count)
    appointments_today.short_description = 'Citas Hoy'
    
    def is_active_badge(self, obj):
        if obj.is_active:
            return format_html('<span style="color: green;">✓ Disponible</span>')
        return format_html('<span style="color: red;">✗ No disponible</span>')
    is_active_badge.short_description = 'Estado'


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = [
        'appointment_id', 'patient_link', 'doctor_name', 'appointment_datetime', 
        'appointment_type_badge', 'status_badge', 'priority_badge', 'room_info'
    ]
    list_filter = [
        'status', 'priority', 'appointment_date', 'appointment_type', 
        'doctor', 'room', 'created_at'
    ]
    search_fields = [
        'patient__user__first_name', 'patient__user__last_name',
        'doctor__first_name', 'doctor__last_name', 'title'
    ]
    date_hierarchy = 'appointment_date'
    readonly_fields = [
        'created_at', 'updated_at', 'cancelled_at', 'created_by', 'cancelled_by'
    ]
    ordering = ('-appointment_date', '-start_time')
    list_per_page = 25
    
    # Acciones personalizadas
    actions = ['confirm_appointments', 'cancel_appointments', 'mark_completed', 'send_reminders']
    
    fieldsets = (
        ('Información Básica', {
            'fields': (
                'patient', 'doctor', 'appointment_type', 'room',
                'appointment_date', 'start_time', 'end_time'
            ),
            'classes': ('wide',)
        }),
        ('Detalles de la Cita', {
            'fields': ('title', 'description', 'status', 'priority'),
            'classes': ('wide',)
        }),
        ('Notas y Observaciones', {
            'fields': ('patient_notes', 'doctor_notes', 'internal_notes'),
            'classes': ('collapse',)
        }),
        ('Información de Cancelación', {
            'fields': ('cancellation_reason', 'cancelled_by', 'cancelled_at'),
            'classes': ('collapse',)
        }),
        ('Metadatos del Sistema', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    # Funciones personalizadas
    def appointment_id(self, obj):
        return f"#{str(obj.id)[:8]}"
    appointment_id.short_description = 'ID'
    appointment_id.admin_order_field = 'id'
    
    def patient_link(self, obj):
        url = reverse('admin:patients_patient_change', args=[obj.patient.pk])
        return format_html(
            '<a href="{}" title="Ver perfil del paciente">{}</a>',
            url, obj.patient.full_name
        )
    patient_link.short_description = 'Paciente'
    patient_link.admin_order_field = 'patient__user__last_name'
    
    def doctor_name(self, obj):
        return obj.doctor.get_full_name()
    doctor_name.short_description = 'Doctor'
    doctor_name.admin_order_field = 'doctor__last_name'
    
    def appointment_datetime(self, obj):
        date_str = obj.appointment_date.strftime('%d/%m/%Y')
        time_str = obj.start_time.strftime('%H:%M')
        # Determinar si es hoy, mañana, etc.
        today = timezone.now().date()
        if obj.appointment_date == today:
            return format_html('<strong style="color: red;">{} a las {}</strong> (HOY)', date_str, time_str)
        elif obj.appointment_date == today + timezone.timedelta(days=1):
            return format_html('<strong style="color: orange;">{} a las {}</strong> (MAÑANA)', date_str, time_str)
        else:
            return format_html('{} a las {}', date_str, time_str)
    appointment_datetime.short_description = 'Fecha y Hora'
    appointment_datetime.admin_order_field = 'appointment_date'
    
    def appointment_type_badge(self, obj):
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 12px; font-size: 11px;">{}</span>',
            obj.appointment_type.color,
            obj.appointment_type.name
        )
    appointment_type_badge.short_description = 'Tipo'
    
    def status_badge(self, obj):
        colors = {
            'scheduled': '#ffc107',
            'confirmed': '#28a745',
            'in_progress': '#007bff',
            'completed': '#6c757d',
            'cancelled': '#dc3545',
            'no_show': '#fd7e14'
        }
        icons = {
            'scheduled': '📅',
            'confirmed': '✅',
            'in_progress': '🔄',
            'completed': '✔️',
            'cancelled': '❌',
            'no_show': '👻'
        }
        color = colors.get(obj.status, '#6c757d')
        icon = icons.get(obj.status, '❓')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 12px; font-size: 11px;">{} {}</span>',
            color, icon, obj.get_status_display()
        )
    status_badge.short_description = 'Estado'
    
    def priority_badge(self, obj):
        colors = {
            'low': '#28a745',
            'normal': '#17a2b8',
            'high': '#fd7e14',
            'urgent': '#dc3545'
        }
        icons = {
            'low': '🟢',
            'normal': '🔵',
            'high': '🟠',
            'urgent': '🔴'
        }
        color = colors.get(obj.priority, '#6c757d')
        icon = icons.get(obj.priority, '⚪')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 12px; font-size: 11px;">{} {}</span>',
            color, icon, obj.get_priority_display()
        )
    priority_badge.short_description = 'Prioridad'
    
    def room_info(self, obj):
        if obj.room:
            return format_html('🏥 {}', obj.room.name)
        return format_html('<span style="color: gray;">Sin asignar</span>')
    room_info.short_description = 'Sala'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'patient__user', 'doctor', 'appointment_type', 'room'
        )
    
    # Acciones personalizadas
    def confirm_appointments(self, request, queryset):
        updated = queryset.filter(status='scheduled').update(status='confirmed')
        self.message_user(request, f'{updated} citas confirmadas exitosamente.')
    confirm_appointments.short_description = "✅ Confirmar citas seleccionadas"
    
    def cancel_appointments(self, request, queryset):
        updated = queryset.filter(
            status__in=['scheduled', 'confirmed']
        ).update(status='cancelled', cancelled_by=request.user)
        self.message_user(request, f'{updated} citas canceladas.')
    cancel_appointments.short_description = "❌ Cancelar citas seleccionadas"
    
    def mark_completed(self, request, queryset):
        updated = queryset.filter(
            status__in=['confirmed', 'in_progress']
        ).update(status='completed')
        self.message_user(request, f'{updated} citas marcadas como completadas.')
    mark_completed.short_description = "✔️ Marcar como completadas"


@admin.register(AppointmentReminder)
class AppointmentReminderAdmin(admin.ModelAdmin):
    list_display = ['appointment_info', 'reminder_type_badge', 'scheduled_for', 'status_badge', 'sent_at']
    list_filter = ['reminder_type', 'status', 'scheduled_for', 'created_at']
    search_fields = ['appointment__patient__user__first_name', 'appointment__patient__user__last_name']
    readonly_fields = ['sent_at', 'created_at', 'updated_at']
    ordering = ('-scheduled_for',)
    
    def appointment_info(self, obj):
        return format_html(
            '<strong>{}</strong><br><small>{}</small>',
            obj.appointment.patient.full_name,
            obj.appointment.appointment_date.strftime('%d/%m/%Y %H:%M')
        )
    appointment_info.short_description = 'Cita'
    
    def reminder_type_badge(self, obj):
        colors = {'email': '#007bff', 'sms': '#28a745', 'call': '#ffc107'}
        color = colors.get(obj.reminder_type, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 8px;">{}</span>',
            color, obj.get_reminder_type_display()
        )
    reminder_type_badge.short_description = 'Tipo'
    
    def status_badge(self, obj):
        colors = {'pending': '#ffc107', 'sent': '#28a745', 'failed': '#dc3545'}
        color = colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 8px;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = 'Estado'
    
    def patient_name(self, obj):
        return obj.patient.user.get_full_name()
    patient_name.short_description = 'Paciente'
    patient_name.admin_order_field = 'patient__user__last_name'
    
    def doctor_name(self, obj):
        return obj.doctor.get_full_name()
    doctor_name.short_description = 'Doctor'
    doctor_name.admin_order_field = 'doctor__last_name'
    
    def status_colored(self, obj):
        colors = {
            'scheduled': '#ffc107',
            'confirmed': '#28a745',
            'in_progress': '#007bff',
            'completed': '#6c757d',
            'cancelled': '#dc3545',
            'no_show': '#fd7e14'
        }
        color = colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 3px;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_colored.short_description = 'Estado'
    
    def priority_colored(self, obj):
        colors = {
            'low': '#28a745',
            'normal': '#ffc107',
            'high': '#fd7e14',
            'urgent': '#dc3545'
        }
        color = colors.get(obj.priority, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 3px;">{}</span>',
            color,
            obj.get_priority_display()
        )
    priority_colored.short_description = 'Prioridad'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'patient__user', 'doctor', 'appointment_type', 'room'
        )
    
    actions = ['confirm_appointments', 'cancel_appointments']
    
    def confirm_appointments(self, request, queryset):
        updated = queryset.filter(status='scheduled').update(status='confirmed')
        self.message_user(
            request, 
            f'{updated} citas confirmadas exitosamente.'
        )
    confirm_appointments.short_description = 'Confirmar citas seleccionadas'
    
    def cancel_appointments(self, request, queryset):
        updated = queryset.filter(
            status__in=['scheduled', 'confirmed']
        ).update(
            status='cancelled',
            cancelled_by=request.user,
            cancellation_reason='Cancelado desde el panel de administración'
        )
        self.message_user(
            request, 
            f'{updated} citas canceladas exitosamente.'
        )
    cancel_appointments.short_description = 'Cancelar citas seleccionadas'