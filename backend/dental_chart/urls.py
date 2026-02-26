from django.urls import path
from . import views

app_name = 'dental_chart'

urlpatterns = [
    path('', views.dental_chart_list, name='list'),
    path('<int:chart_id>/', views.dental_chart_detail, name='detail'),
    path('create/<int:patient_id>/', views.dental_chart_create, name='create'),
    path('update-tooth/', views.update_tooth_status, name='update_tooth'),
]