"""
Vistas principales del sistema
"""
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.shortcuts import redirect


@api_view(['GET'])
def api_root(request):
    """
    Vista raíz de la API que muestra información del sistema
    """
    return Response({
        'message': 'Sistema de Gestión de Ortodoncia - API REST',
        'version': '1.0.0',
        'endpoints': {
            'authentication': '/api/v1/auth/',
            'patients': '/api/v1/patients/',
            'appointments': '/api/v1/appointments/',
            'medical_records': '/api/v1/medical-records/',
            'admin': '/admin/',
            'api_docs': '/api/docs/',
            'api_schema': '/api/schema/',
        },
        'status': 'Sistema funcionando correctamente'
    })


def home_redirect(request):
    """
    Redirige desde la raíz a la documentación de la API
    """
    return redirect('/api/docs/')