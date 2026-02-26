"""
URLs para la aplicación de citas
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'appointments'

router = DefaultRouter()
router.register(r'types', views.AppointmentTypeViewSet, basename='appointmenttype')
router.register(r'rooms', views.RoomViewSet, basename='room')
router.register(r'appointments', views.AppointmentViewSet, basename='appointment')
router.register(r'reminders', views.AppointmentReminderViewSet, basename='reminder')

urlpatterns = [
    path('doctor/agenda/', views.doctor_agenda_view, name='doctor_agenda'),
    path('', include(router.urls)),
]