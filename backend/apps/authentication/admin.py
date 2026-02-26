from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.db.models import Count
from .models import User, Specialty, DoctorSchedule
from .forms import CustomUserCreationForm, CustomUserChangeForm


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    # Formularios personalizados
    form = CustomUserChangeForm
    add_form = CustomUserCreationForm
    
    list_display = (
        'username', 'email', 'full_name_display', 'role_badge', 
        'is_active_badge', 'last_login_display', 'date_joined'
    )
    list_filter = ('role', 'is_active', 'is_staff', 'is_superuser', 'date_joined', 'gender')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'phone', 'mobile')
    ordering = ('-date_joined',)
    list_per_page = 25
    
    # Acciones personalizadas
    actions = ['activate_users', 'deactivate_users', 'reset_passwords']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Información Personal Adicional', {
            'fields': ('role', 'profile_picture', 'birth_date', 'gender', 'phone', 'mobile'),
            'classes': ('wide',)
        }),
        ('Dirección', {
            'fields': ('street', 'neighborhood', 'city', 'state', 'postal_code', 'country'),
            'classes': ('collapse', 'wide')
        }),
        ('Información Profesional', {
            'fields': ('professional_license', 'specialties'),
            'classes': ('collapse', 'wide')
        }),
        ('Configuraciones', {
            'fields': ('receive_notifications', 'language', 'timezone'),
            'classes': ('collapse',)
        }),
    )
    
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Información Personal', {
            'fields': ('email', 'first_name', 'last_name', 'role'),
            'classes': ('wide',)
        }),
        ('Información de Contacto', {
            'fields': ('phone', 'mobile'),
            'classes': ('wide',)
        }),
    )
    
    # Funciones personalizadas para mostrar información
    def full_name_display(self, obj):
        return obj.get_full_name() or obj.username
    full_name_display.short_description = 'Nombre Completo'
    full_name_display.admin_order_field = 'first_name'
    
    def role_badge(self, obj):
        colors = {
            'admin': '#dc3545',
            'doctor': '#007bff',
            'patient': '#28a745',
            'staff': '#6c757d'
        }
        color = colors.get(obj.role, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 12px; font-size: 11px;">{}</span>',
            color,
            obj.get_role_display()
        )
    role_badge.short_description = 'Rol'
    role_badge.admin_order_field = 'role'
    
    def is_active_badge(self, obj):
        if obj.is_active:
            return format_html('<span style="color: green;">✓ Activo</span>')
        return format_html('<span style="color: red;">✗ Inactivo</span>')
    is_active_badge.short_description = 'Estado'
    is_active_badge.admin_order_field = 'is_active'
    
    def last_login_display(self, obj):
        if obj.last_login:
            return obj.last_login.strftime('%d/%m/%Y %H:%M')
        return 'Nunca'
    last_login_display.short_description = 'Último Acceso'
    last_login_display.admin_order_field = 'last_login'
    
    # Acciones personalizadas
    def activate_users(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} usuarios activados.')
    activate_users.short_description = "Activar usuarios seleccionados"
    
    def deactivate_users(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} usuarios desactivados.')
    deactivate_users.short_description = "Desactivar usuarios seleccionados"


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ('name', 'color_preview', 'doctors_count', 'is_active_badge', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    ordering = ('name',)
    
    def color_preview(self, obj):
        return format_html(
            '<span style="background-color: {}; padding: 2px 8px; border-radius: 3px; color: white;">{}</span>',
            obj.color,
            obj.color
        )
    color_preview.short_description = 'Color'
    
    def doctors_count(self, obj):
        return obj.users.filter(role='doctor').count()
    doctors_count.short_description = 'Doctores'
    
    def is_active_badge(self, obj):
        if obj.is_active:
            return format_html('<span style="color: green;">✓ Activo</span>')
        return format_html('<span style="color: red;">✗ Inactivo</span>')
    is_active_badge.short_description = 'Estado'


@admin.register(DoctorSchedule)
class DoctorScheduleAdmin(admin.ModelAdmin):
    list_display = (
        'doctor_name', 'weekday_display', 'time_range', 
        'appointment_duration', 'slots_available', 'is_active'
    )
    list_filter = ('weekday', 'doctor', 'is_active')
    search_fields = ('doctor__first_name', 'doctor__last_name')
    ordering = ('doctor', 'weekday', 'start_time')
    
    def doctor_name(self, obj):
        return obj.doctor.get_full_name()
    doctor_name.short_description = 'Doctor'
    doctor_name.admin_order_field = 'doctor__first_name'
    
    def weekday_display(self, obj):
        return obj.get_weekday_display()
    weekday_display.short_description = 'Día'
    weekday_display.admin_order_field = 'weekday'
    
    def time_range(self, obj):
        return f"{obj.start_time.strftime('%H:%M')} - {obj.end_time.strftime('%H:%M')}"
    time_range.short_description = 'Horario'
    
    def slots_available(self, obj):
        # Calcular slots disponibles basado en duración
        total_minutes = (obj.end_time.hour * 60 + obj.end_time.minute) - (obj.start_time.hour * 60 + obj.start_time.minute)
        slots = total_minutes // obj.appointment_duration
        return f"{slots} slots"
    slots_available.short_description = 'Slots Disponibles'