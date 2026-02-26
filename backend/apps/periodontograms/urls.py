from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PeriodontogramViewSet, PeriodontogramTemplateViewSet, PeriodontogramReportViewSet

router = DefaultRouter()
router.register(r'periodontograms', PeriodontogramViewSet)
router.register(r'templates', PeriodontogramTemplateViewSet)
router.register(r'reports', PeriodontogramReportViewSet)

urlpatterns = [
    path('', include(router.urls)),
]