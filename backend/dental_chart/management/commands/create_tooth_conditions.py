from django.core.management.base import BaseCommand
from dental_chart.models import ToothCondition

class Command(BaseCommand):
    help = 'Crea las condiciones dentales iniciales'

    def handle(self, *args, **options):
        conditions = [
            ('healthy', '#28a745', 'Diente sano'),
            ('caries', '#dc3545', 'Caries dental'),
            ('restoration', '#007bff', 'Restauración (amalgama, resina, etc.)'),
            ('crown', '#ffc107', 'Corona protésica'),
            ('extraction', '#000000', 'Extracción indicada'),
            ('implant', '#6f42c1', 'Implante dental'),
            ('endodontics', '#fd7e14', 'Tratamiento endodóntico'),
            ('fracture', '#e83e8c', 'Fractura dental'),
            ('mobility', '#20c997', 'Movilidad dental'),
            ('absent', '#6c757d', 'Diente ausente'),
            ('bridge', '#17a2b8', 'Puente protésico'),
            ('orthodontic', '#795548', 'Aparatología ortodóntica'),
        ]

        created_count = 0
        for name, color, description in conditions:
            condition, created = ToothCondition.objects.get_or_create(
                name=name,
                defaults={
                    'color': color,
                    'description': description
                }
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Creada condición: {condition.get_name_display()}')
                )

        if created_count > 0:
            self.stdout.write(
                self.style.SUCCESS(f'Se crearon {created_count} condiciones dentales.')
            )
        else:
            self.stdout.write(
                self.style.WARNING('Todas las condiciones ya existían.')
            )