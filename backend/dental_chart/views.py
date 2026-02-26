from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from apps.patients.models import Patient
from .models import DentalChart, ToothCondition, ToothStatus
import json

@login_required
def dental_chart_list(request):
    """Vista para listar todos los odontogramas"""
    dental_charts = DentalChart.objects.select_related('patient', 'created_by').all()
    return render(request, 'dental_chart/list.html', {
        'dental_charts': dental_charts
    })

@login_required
def dental_chart_detail(request, chart_id):
    """Vista para ver un odontograma específico"""
    dental_chart = get_object_or_404(DentalChart, id=chart_id)
    tooth_statuses = dental_chart.tooth_statuses.select_related('condition').all()
    tooth_conditions = ToothCondition.objects.all()
    
    # Crear diccionario con estados de dientes para fácil acceso en template
    tooth_status_dict = {status.tooth_number: status for status in tooth_statuses}
    
    return render(request, 'dental_chart/detail.html', {
        'dental_chart': dental_chart,
        'tooth_statuses': tooth_status_dict,
        'tooth_conditions': tooth_conditions
    })

@login_required
def dental_chart_create(request, patient_id):
    """Vista para crear un nuevo odontograma"""
    patient = get_object_or_404(Patient, id=patient_id)
    
    if request.method == 'POST':
        notes = request.POST.get('notes', '')
        
        # Crear el odontograma
        dental_chart = DentalChart.objects.create(
            patient=patient,
            created_by=request.user,
            notes=notes
        )
        
        messages.success(request, f'Odontograma creado exitosamente para {patient.get_full_name()}')
        return redirect('dental_chart:detail', chart_id=dental_chart.id)
    
    return render(request, 'dental_chart/create.html', {
        'patient': patient
    })

@csrf_exempt
@require_http_methods(["POST"])
@login_required
def update_tooth_status(request):
    """Vista AJAX para actualizar el estado de un diente"""
    try:
        data = json.loads(request.body)
        chart_id = data.get('chart_id')
        tooth_number = data.get('tooth_number')
        condition_name = data.get('condition')
        notes = data.get('notes', '')
        surfaces = data.get('surfaces', {})
        
        dental_chart = get_object_or_404(DentalChart, id=chart_id)
        condition = get_object_or_404(ToothCondition, name=condition_name)
        
        # Actualizar o crear el estado del diente
        tooth_status, created = ToothStatus.objects.update_or_create(
            dental_chart=dental_chart,
            tooth_number=tooth_number,
            defaults={
                'condition': condition,
                'notes': notes,
                'surface_mesial': surfaces.get('mesial', False),
                'surface_distal': surfaces.get('distal', False),
                'surface_oclusal': surfaces.get('oclusal', False),
                'surface_vestibular': surfaces.get('vestibular', False),
                'surface_lingual': surfaces.get('lingual', False),
            }
        )
        
        return JsonResponse({
            'success': True,
            'message': f'Diente {tooth_number} actualizado correctamente',
            'color': condition.color
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=400)
