"""
URLs para expedientes médicos electrónicos
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'medical_records'

router = DefaultRouter()
router.register(r'records', views.MedicalRecordViewSet, basename='medicalrecord')
router.register(r'odontograms', views.OdontogramViewSet, basename='odontogram')
router.register(r'periodontograms', views.PeriodontogramViewSet, basename='periodontogram')
router.register(r'consents', views.ConsentViewSet, basename='consent')
router.register(r'attachments', views.MedicalRecordAttachmentViewSet, basename='attachment')

urlpatterns = [
    path('', include(router.urls)),
]