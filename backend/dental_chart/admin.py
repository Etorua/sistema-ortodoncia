from django.contrib import admin
from .models import DentalChart, ToothCondition, ToothStatus

@admin.register(ToothCondition)
class ToothConditionAdmin(admin.ModelAdmin):
    list_display = ['get_name_display', 'color', 'description']
    list_filter = ['name']
    search_fields = ['name', 'description']

@admin.register(DentalChart)
class DentalChartAdmin(admin.ModelAdmin):
    list_display = ['patient', 'created_at', 'created_by', 'notes']
    list_filter = ['created_at', 'created_by']
    search_fields = ['patient__first_name', 'patient__last_name', 'notes']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(ToothStatus)
class ToothStatusAdmin(admin.ModelAdmin):
    list_display = ['dental_chart', 'tooth_number', 'condition', 'notes']
    list_filter = ['condition', 'tooth_number']
    search_fields = ['dental_chart__patient__first_name', 'dental_chart__patient__last_name', 'notes']
