"""
DENTAL ERP - Sistema Integral de Gestión para Clínicas Dentales
Arquitectura tipo SAP - Nivel Empresarial

Core del sistema ERP con módulos integrados:
- CRM de Pacientes
- Sistema Financiero Completo  
- Gestión de Inventario
- Recursos Humanos
- Business Intelligence
- Gestión de Calidad
- Workflows Automatizados
"""

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from decimal import Decimal
import uuid


# ============================================================================
# CORE MODELS - Base del ERP
# ============================================================================

class BaseModel(models.Model):
    """
    Modelo base para todo el ERP con auditoría completa
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True, db_index=True)
    created_by = models.ForeignKey('User', on_delete=models.SET_NULL, null=True, 
                                   related_name='%(class)s_created')
    updated_by = models.ForeignKey('User', on_delete=models.SET_NULL, null=True,
                                   related_name='%(class)s_updated')
    is_active = models.BooleanField(default=True, db_index=True)
    version = models.PositiveIntegerField(default=1)
    
    class Meta:
        abstract = True


class Company(BaseModel):
    """
    Configuración de la empresa - Multi-tenant ready
    """
    name = models.CharField(max_length=200, verbose_name='Nombre de la Empresa')
    legal_name = models.CharField(max_length=200, verbose_name='Razón Social')
    tax_id = models.CharField(max_length=50, unique=True, verbose_name='RFC/NIT')
    address = models.TextField(verbose_name='Dirección')
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    website = models.URLField(blank=True)
    logo = models.ImageField(upload_to='company/logos/', blank=True)
    
    # Configuraciones del sistema
    currency = models.CharField(max_length=3, default='MXN')
    timezone = models.CharField(max_length=50, default='America/Mexico_City')
    date_format = models.CharField(max_length=20, default='DD/MM/YYYY')
    
    class Meta:
        verbose_name = 'Empresa'
        verbose_name_plural = 'Empresas'
        
    def __str__(self):
        return self.name


class User(AbstractUser):
    """
    Usuario del sistema ERP con roles específicos
    """
    ROLES = [
        ('super_admin', 'Super Administrador'),
        ('admin', 'Administrador'),
        ('doctor', 'Doctor/Dentista'),
        ('hygienist', 'Higienista'),
        ('assistant', 'Asistente Dental'),
        ('receptionist', 'Recepcionista'),
        ('accountant', 'Contador'),
        ('manager', 'Gerente'),
        ('patient', 'Paciente'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    role = models.CharField(max_length=20, choices=ROLES, default='patient')
    employee_id = models.CharField(max_length=20, blank=True, unique=True)
    
    # Información profesional
    professional_license = models.CharField(max_length=50, blank=True)
    specializations = models.JSONField(default=list, blank=True)
    hire_date = models.DateField(null=True, blank=True)
    salary = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Configuraciones personales
    company = models.ForeignKey(Company, on_delete=models.CASCADE, null=True)
    language = models.CharField(max_length=5, default='es')
    theme = models.CharField(max_length=20, default='light')
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'
        indexes = [
            models.Index(fields=['email', 'role']),
            models.Index(fields=['company', 'is_active']),
        ]


class AuditLog(models.Model):
    """
    Log de auditoría para trazabilidad completa
    """
    ACTION_TYPES = [
        ('create', 'Crear'),
        ('update', 'Actualizar'),
        ('delete', 'Eliminar'),
        ('view', 'Ver'),
        ('login', 'Iniciar Sesión'),
        ('logout', 'Cerrar Sesión'),
        ('export', 'Exportar'),
        ('import', 'Importar'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=20, choices=ACTION_TYPES)
    model_name = models.CharField(max_length=100)
    object_id = models.CharField(max_length=100)
    changes = models.JSONField(default=dict)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    
    class Meta:
        verbose_name = 'Log de Auditoría'
        verbose_name_plural = 'Logs de Auditoría'
        indexes = [
            models.Index(fields=['timestamp', 'user']),
            models.Index(fields=['model_name', 'action']),
        ]


# ============================================================================
# CRM - GESTIÓN DE PACIENTES
# ============================================================================

class PatientCategory(BaseModel):
    """
    Categorías de pacientes para segmentación
    """
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    color = models.CharField(max_length=7, default='#007bff')  # Hex color
    discount_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    class Meta:
        verbose_name = 'Categoría de Paciente'
        verbose_name_plural = 'Categorías de Pacientes'


class Patient(BaseModel):
    """
    Paciente con CRM completo
    """
    GENDER_CHOICES = [
        ('M', 'Masculino'),
        ('F', 'Femenino'),
        ('O', 'Otro'),
    ]
    
    MARITAL_STATUS = [
        ('single', 'Soltero/a'),
        ('married', 'Casado/a'),
        ('divorced', 'Divorciado/a'),
        ('widowed', 'Viudo/a'),
    ]
    
    # Información personal
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    patient_number = models.CharField(max_length=20, unique=True)
    birth_date = models.DateField()
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    marital_status = models.CharField(max_length=20, choices=MARITAL_STATUS, blank=True)
    occupation = models.CharField(max_length=100, blank=True)
    
    # Información de contacto
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=10)
    emergency_contact_name = models.CharField(max_length=200)
    emergency_contact_phone = models.CharField(max_length=20)
    
    # CRM
    category = models.ForeignKey(PatientCategory, on_delete=models.SET_NULL, null=True)
    referral_source = models.CharField(max_length=100, blank=True)
    marketing_consent = models.BooleanField(default=False)
    
    # Información médica básica
    allergies = models.TextField(blank=True)
    medications = models.TextField(blank=True)
    medical_conditions = models.TextField(blank=True)
    insurance_provider = models.CharField(max_length=100, blank=True)
    insurance_policy = models.CharField(max_length=50, blank=True)
    
    # Métricas de negocio
    total_spent = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    lifetime_value = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    last_visit = models.DateTimeField(null=True, blank=True)
    next_visit = models.DateTimeField(null=True, blank=True)
    satisfaction_score = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True, blank=True
    )
    
    class Meta:
        verbose_name = 'Paciente'
        verbose_name_plural = 'Pacientes'
        indexes = [
            models.Index(fields=['patient_number']),
            models.Index(fields=['category', 'is_active']),
            models.Index(fields=['last_visit']),
        ]
    
    def __str__(self):
        return f"{self.patient_number} - {self.user.get_full_name()}"


# ============================================================================
# SISTEMA FINANCIERO
# ============================================================================

class PaymentMethod(BaseModel):
    """
    Métodos de pago disponibles
    """
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    fee_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    is_electronic = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = 'Método de Pago'
        verbose_name_plural = 'Métodos de Pago'


class TreatmentPlan(BaseModel):
    """
    Plan de tratamiento con presupuesto
    """
    STATUS_CHOICES = [
        ('draft', 'Borrador'),
        ('presented', 'Presentado'),
        ('approved', 'Aprobado'),
        ('in_progress', 'En Progreso'),
        ('completed', 'Completado'),
        ('cancelled', 'Cancelado'),
    ]
    
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='treatment_plans')
    plan_number = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Información financiera
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    discount_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    final_amount = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Fechas
    presentation_date = models.DateTimeField(null=True, blank=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    start_date = models.DateField(null=True, blank=True)
    estimated_completion = models.DateField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Plan de Tratamiento'
        verbose_name_plural = 'Planes de Tratamiento'
        indexes = [
            models.Index(fields=['plan_number']),
            models.Index(fields=['patient', 'status']),
        ]


class Invoice(BaseModel):
    """
    Facturación integral
    """
    STATUS_CHOICES = [
        ('draft', 'Borrador'),
        ('sent', 'Enviada'),
        ('paid', 'Pagada'),
        ('overdue', 'Vencida'),
        ('cancelled', 'Cancelada'),
    ]
    
    invoice_number = models.CharField(max_length=20, unique=True)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='invoices')
    treatment_plan = models.ForeignKey(TreatmentPlan, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Información de facturación
    issue_date = models.DateField(default=timezone.now)
    due_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Montos
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=16)  # IVA México
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    balance = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Información fiscal
    tax_id = models.CharField(max_length=50, blank=True)  # RFC del paciente
    fiscal_address = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'Factura'
        verbose_name_plural = 'Facturas'
        indexes = [
            models.Index(fields=['invoice_number']),
            models.Index(fields=['patient', 'status']),
            models.Index(fields=['due_date', 'status']),
        ]


# ============================================================================
# GESTIÓN DE INVENTARIO
# ============================================================================

class Supplier(BaseModel):
    """
    Proveedores
    """
    name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.TextField()
    tax_id = models.CharField(max_length=50)
    payment_terms = models.CharField(max_length=100)  # Ej: "30 días"
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        default=5
    )
    
    class Meta:
        verbose_name = 'Proveedor'
        verbose_name_plural = 'Proveedores'


class ProductCategory(BaseModel):
    """
    Categorías de productos/materiales
    """
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True)
    
    class Meta:
        verbose_name = 'Categoría de Producto'
        verbose_name_plural = 'Categorías de Productos'


class Product(BaseModel):
    """
    Productos/Materiales dentales
    """
    PRODUCT_TYPES = [
        ('material', 'Material'),
        ('instrument', 'Instrumento'),
        ('equipment', 'Equipo'),
        ('medication', 'Medicamento'),
        ('consumable', 'Consumible'),
    ]
    
    sku = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.ForeignKey(ProductCategory, on_delete=models.SET_NULL, null=True)
    product_type = models.CharField(max_length=20, choices=PRODUCT_TYPES)
    
    # Información de inventario
    current_stock = models.IntegerField(default=0)
    minimum_stock = models.IntegerField(default=0)
    maximum_stock = models.IntegerField(default=0)
    unit_of_measure = models.CharField(max_length=20, default='pza')
    
    # Información financiera
    cost_price = models.DecimalField(max_digits=10, decimal_places=2)
    selling_price = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Información del proveedor
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True)
    supplier_sku = models.CharField(max_length=50, blank=True)
    
    # Información adicional
    expiry_date = models.DateField(null=True, blank=True)
    batch_number = models.CharField(max_length=50, blank=True)
    
    class Meta:
        verbose_name = 'Producto'
        verbose_name_plural = 'Productos'
        indexes = [
            models.Index(fields=['sku']),
            models.Index(fields=['category', 'product_type']),
            models.Index(fields=['current_stock']),
        ]
    
    def __str__(self):
        return f"{self.sku} - {self.name}"


# ============================================================================
# BUSINESS INTELLIGENCE
# ============================================================================

class KPI(BaseModel):
    """
    Indicadores clave de rendimiento
    """
    name = models.CharField(max_length=100)
    description = models.TextField()
    formula = models.TextField()  # Fórmula de cálculo
    target_value = models.DecimalField(max_digits=15, decimal_places=2)
    current_value = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    unit = models.CharField(max_length=20)  # %, $, unidades, etc.
    
    # Configuración
    update_frequency = models.CharField(max_length=20, default='daily')  # daily, weekly, monthly
    last_calculated = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'KPI'
        verbose_name_plural = 'KPIs'


class Report(BaseModel):
    """
    Reportes del sistema
    """
    REPORT_TYPES = [
        ('financial', 'Financiero'),
        ('clinical', 'Clínico'),
        ('operational', 'Operacional'),
        ('marketing', 'Marketing'),
        ('inventory', 'Inventario'),
        ('hr', 'Recursos Humanos'),
    ]
    
    name = models.CharField(max_length=200)
    report_type = models.CharField(max_length=20, choices=REPORT_TYPES)
    description = models.TextField()
    query = models.TextField()  # SQL query o configuración
    parameters = models.JSONField(default=dict)
    
    # Configuración de ejecución
    is_scheduled = models.BooleanField(default=False)
    schedule_frequency = models.CharField(max_length=20, blank=True)
    recipients = models.JSONField(default=list)  # Lista de emails
    
    class Meta:
        verbose_name = 'Reporte'
        verbose_name_plural = 'Reportes'