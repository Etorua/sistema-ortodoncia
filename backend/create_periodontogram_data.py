#!/usr/bin/env python
import os
import sys
import django
from datetime import date, timedelta
import random

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
django.setup()

from apps.periodontograms.models import Periodontogram, PeriodontogramTemplate, PeriodontogramReport
from apps.patients.models import Patient

def create_periodontogram_data():
    print("Creando datos de ejemplo para periodontogramas...")
    
    # Crear plantillas de periodontograma
    templates = [
        {
            'name': 'Examen Inicial Completo',
            'description': 'Plantilla para el primer examen periodontal completo del paciente',
            'is_default': True
        },
        {
            'name': 'Control de Mantenimiento',
            'description': 'Plantilla para citas de mantenimiento periodontal',
            'is_default': False
        },
        {
            'name': 'Post-Tratamiento',
            'description': 'Evaluación después del tratamiento periodontal',
            'is_default': False
        }
    ]
    
    for template_data in templates:
        template, created = PeriodontogramTemplate.objects.get_or_create(
            name=template_data['name'],
            defaults=template_data
        )
        if created:
            print(f"✓ Plantilla creada: {template.name}")
    
    # Obtener algunos pacientes existentes
    patients = list(Patient.objects.all()[:5])
    
    if not patients:
        print("⚠️ No hay pacientes en el sistema. Creando algunos...")
        # Aquí podrías crear algunos pacientes básicos si no existen
        return
    
    # Crear datos de periodontograma para algunos pacientes
    surfaces = ['mesial', 'distal', 'vestibular', 'lingual']
    exam_dates = [date.today() - timedelta(days=x) for x in [0, 30, 60, 90]]
    
    periodontograms_created = 0
    
    for patient in patients[:3]:  # Solo para los primeros 3 pacientes
        for exam_date in exam_dates[:2]:  # 2 exámenes por paciente
            # Crear datos para algunos dientes (por ejemplo, dientes 1-8 y 25-32)
            teeth_to_examine = list(range(1, 9)) + list(range(25, 33))
            
            healthy_sites = 0
            gingivitis_sites = 0
            periodontitis_sites = 0
            total_bleeding = 0
            total_plaque = 0
            total_measurements = 0
            probing_depths = []
            
            for tooth in teeth_to_examine:
                for surface in surfaces:
                    # Generar datos realistas
                    probing_depth = random.choices(
                        [1, 2, 3, 4, 5, 6, 7, 8], 
                        weights=[5, 15, 25, 20, 15, 10, 5, 5]
                    )[0]
                    
                    attachment_level = probing_depth + random.randint(-1, 2)
                    if attachment_level < 0:
                        attachment_level = 0
                    
                    gingival_margin = random.randint(-2, 3)
                    bleeding = random.choice([True, False]) if probing_depth >= 3 else False
                    suppuration = random.choice([True, False]) if probing_depth >= 5 else False
                    plaque_index = random.choices([0, 1, 2, 3], weights=[30, 40, 20, 10])[0]
                    mobility = random.choices([0, 1, 2, 3], weights=[70, 20, 8, 2])[0]
                    
                    periodontogram, created = Periodontogram.objects.get_or_create(
                        patient=patient,
                        tooth_number=tooth,
                        surface=surface,
                        exam_date=exam_date,
                        defaults={
                            'probing_depth': probing_depth,
                            'attachment_level': attachment_level,
                            'gingival_margin': gingival_margin,
                            'bleeding_on_probing': bleeding,
                            'suppuration': suppuration,
                            'plaque_index': plaque_index,
                            'mobility': mobility,
                            'notes': f"Examen periodontal - {surface} del diente {tooth}"
                        }
                    )
                    
                    if created:
                        periodontograms_created += 1
                    probing_depths.append(probing_depth)
                    
                    # Contar para estadísticas
                    status = periodontogram.periodontal_status
                    if status == 'Saludable':
                        healthy_sites += 1
                    elif status == 'Gingivitis':
                        gingivitis_sites += 1
                    else:
                        periodontitis_sites += 1
                    
                    if bleeding:
                        total_bleeding += 1
                    if plaque_index > 0:
                        total_plaque += 1
                    
                    total_measurements += 1
            
            # Crear reporte del examen
            if total_measurements > 0:
                bleeding_percentage = (total_bleeding / total_measurements) * 100
                plaque_percentage = (total_plaque / total_measurements) * 100
                avg_probing_depth = sum(probing_depths) / len(probing_depths)
                
                # Generar recomendaciones basadas en los resultados
                recommendations = []
                if bleeding_percentage > 25:
                    recommendations.append("Mejorar higiene oral diaria")
                if avg_probing_depth > 4:
                    recommendations.append("Considerar terapia periodontal no quirúrgica")
                if periodontitis_sites > healthy_sites:
                    recommendations.append("Evaluación periodontal especializada")
                if plaque_percentage > 30:
                    recommendations.append("Instrucción reforzada de higiene oral")
                
                if not recommendations:
                    recommendations.append("Continuar con higiene oral actual y controles regulares")
                
                next_visit = exam_date + timedelta(days=90 if avg_probing_depth < 4 else 60)
                
                report, created = PeriodontogramReport.objects.get_or_create(
                    patient=patient,
                    exam_date=exam_date,
                    defaults={
                        'total_teeth_examined': len(teeth_to_examine),
                        'healthy_sites': healthy_sites,
                        'gingivitis_sites': gingivitis_sites,
                        'periodontitis_sites': periodontitis_sites,
                        'average_probing_depth': round(avg_probing_depth, 2),
                        'bleeding_percentage': round(bleeding_percentage, 2),
                        'plaque_percentage': round(plaque_percentage, 2),
                        'treatment_recommendations': "; ".join(recommendations),
                        'next_visit_date': next_visit
                    }
                )
                
                if created:
                    print(f"✓ Reporte creado para {patient.full_name} - {exam_date}")
    
    print(f"\n✅ Datos de periodontogramas creados exitosamente:")
    print(f"   - {periodontograms_created} mediciones periodontales")
    print(f"   - {PeriodontogramReport.objects.count()} reportes de exámenes")
    print(f"   - {PeriodontogramTemplate.objects.count()} plantillas disponibles")

if __name__ == '__main__':
    create_periodontogram_data()