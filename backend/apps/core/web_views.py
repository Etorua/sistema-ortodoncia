"""
Vistas web principales para el sistema de ortodoncia
Sistema web funcional y simple
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import datetime, timedelta
from django.db.models import Count

from apps.authentication.models import User
from apps.patients.models import Patient
from apps.appointments.models import Appointment
from apps.medical_records.models import MedicalRecord


def login_view(request):
    """Vista de login funcional"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        # Buscar usuario por email primero
        try:
            user_obj = User.objects.get(email=email)
            # Autenticar con el username del usuario encontrado
            user = authenticate(request, username=user_obj.username, password=password)
        except User.DoesNotExist:
            user = None
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Bienvenido {user.get_full_name()}')
            return redirect('dashboard')
        else:
            messages.error(request, 'Email o contraseña incorrectos')
    
    return render(request, 'login.html')


def logout_view(request):
    """Vista de logout"""
    logout(request)
    messages.info(request, 'Sesión cerrada correctamente')
    return redirect('login')


@login_required
def dashboard_view(request):
    """Dashboard principal con estadísticas"""
    today = timezone.now().date()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)
    
    # Estadísticas
    total_patients = Patient.objects.count()
    appointments_today = Appointment.objects.filter(start_time__date=today).count()
    appointments_week = Appointment.objects.filter(
        start_time__date__range=[week_start, week_end]
    ).count()
    total_records = MedicalRecord.objects.count()
    
    # Citas de hoy
    todays_appointments = Appointment.objects.filter(
        start_time__date=today
    ).select_related('patient__user', 'appointment_type').order_by('start_time')[:5]
    
    context = {
        'total_patients': total_patients,
        'appointments_today': appointments_today,
        'appointments_week': appointments_week,
        'total_records': total_records,
        'todays_appointments': todays_appointments,
    }
    
    return render(request, 'dashboard.html', context)


@login_required
def patients_list_view(request):
    """Lista de pacientes"""
    patients = Patient.objects.select_related('user').all()
    search = request.GET.get('search', '')
    
    if search:
        patients = patients.filter(
            user__first_name__icontains=search
        ) | patients.filter(
            user__last_name__icontains=search
        ) | patients.filter(
            user__email__icontains=search
        ) | patients.filter(
            insurance_number__icontains=search
        )
    
    context = {
        'patients': patients,
        'search': search,
    }
    return render(request, 'patients/list.html', context)


@login_required
def patient_detail_view(request, patient_id):
    """Detalle de paciente"""
    patient = get_object_or_404(Patient, id=patient_id)
    
    # Obtener citas del paciente
    appointments = Appointment.objects.filter(
        patient=patient
    ).select_related('appointment_type').order_by('-appointment_date', '-start_time')[:10]
    
    # Obtener expediente médico
    try:
        medical_record = MedicalRecord.objects.get(patient=patient)
    except MedicalRecord.DoesNotExist:
        medical_record = None
    
    context = {
        'patient': patient,
        'appointments': appointments,
        'medical_record': medical_record,
    }
    return render(request, 'patients/detail.html', context)


@login_required
def patient_create_view(request):
    """Crear nuevo paciente"""
    if request.method == 'POST':
        # Datos del usuario
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        birth_date = request.POST.get('birth_date')
        
        # Datos del paciente
        medical_history = request.POST.get('medical_history', '')
        allergies = request.POST.get('allergies', '')
        current_medications = request.POST.get('current_medications', '')
        referred_by = request.POST.get('referred_by', '')
        insurance_provider = request.POST.get('insurance_provider', '')
        insurance_number = request.POST.get('insurance_number', '')
        notes = request.POST.get('notes', '')
        
        try:
            # Crear usuario
            user = User.objects.create_user(
                username=email,
                email=email,
                first_name=first_name,
                last_name=last_name,
                phone=phone,
                role='patient'
            )
            
            if birth_date:
                from datetime import datetime
                user.birth_date = datetime.strptime(birth_date, '%Y-%m-%d').date()
                user.save()
            
            # Crear perfil de paciente
            patient = Patient.objects.create(
                user=user,
                medical_history=medical_history,
                allergies=allergies,
                current_medications=current_medications,
                referred_by=referred_by,
                insurance_provider=insurance_provider,
                insurance_number=insurance_number,
                notes=notes
            )
            
            messages.success(request, f'Paciente {patient.full_name} creado exitosamente')
            return redirect('patient_detail', patient_id=patient.id)
            
        except Exception as e:
            messages.error(request, f'Error al crear paciente: {str(e)}')
    
    return render(request, 'patients/create.html')


@login_required
def patient_edit_view(request, patient_id):
    """Editar paciente existente"""
    patient = get_object_or_404(Patient, id=patient_id)
    
    if request.method == 'POST':
        # Actualizar datos del usuario
        patient.user.first_name = request.POST.get('first_name')
        patient.user.last_name = request.POST.get('last_name')
        patient.user.email = request.POST.get('email')
        patient.user.phone = request.POST.get('phone')
        
        birth_date = request.POST.get('birth_date')
        if birth_date:
            from datetime import datetime
            patient.user.birth_date = datetime.strptime(birth_date, '%Y-%m-%d').date()
        
        patient.user.save()
        
        # Actualizar datos del paciente
        patient.medical_history = request.POST.get('medical_history', '')
        patient.allergies = request.POST.get('allergies', '')
        patient.current_medications = request.POST.get('current_medications', '')
        patient.referred_by = request.POST.get('referred_by', '')
        patient.insurance_provider = request.POST.get('insurance_provider', '')
        patient.insurance_number = request.POST.get('insurance_number', '')
        patient.notes = request.POST.get('notes', '')
        patient.save()
        
        messages.success(request, f'Información de {patient.full_name} actualizada exitosamente')
        return redirect('patient_detail', patient_id=patient.id)
    
    context = {
        'patient': patient,
    }
    return render(request, 'patients/edit.html', context)


@login_required
def patient_schedule_appointment_view(request, patient_id):
    """Programar nueva cita para un paciente"""
    patient = get_object_or_404(Patient, id=patient_id)
    
    if request.method == 'POST':
        from apps.appointments.models import AppointmentType, Room
        
        # Obtener datos del formulario
        appointment_date = request.POST.get('appointment_date')
        start_time = request.POST.get('start_time')
        appointment_type_id = request.POST.get('appointment_type')
        doctor_id = request.POST.get('doctor')
        room_id = request.POST.get('room')
        title = request.POST.get('title')
        description = request.POST.get('description', '')
        
        try:
            from datetime import datetime, timedelta
            
            # Calcular hora de fin (1 hora después por defecto)
            start_datetime = datetime.strptime(start_time, '%H:%M').time()
            end_datetime = (datetime.combine(datetime.today(), start_datetime) + timedelta(hours=1)).time()
            
            appointment = Appointment.objects.create(
                patient=patient,
                doctor_id=doctor_id,
                appointment_type_id=appointment_type_id,
                room_id=room_id if room_id else None,
                title=title,
                description=description,
                appointment_date=datetime.strptime(appointment_date, '%Y-%m-%d').date(),
                start_time=start_datetime,
                end_time=end_datetime,
                status='scheduled'
            )
            
            messages.success(request, f'Cita programada exitosamente para {patient.full_name}')
            return redirect('patient_detail', patient_id=patient.id)
            
        except Exception as e:
            messages.error(request, f'Error al programar cita: {str(e)}')
    
    # Obtener datos para el formulario
    from apps.appointments.models import AppointmentType, Room
    appointment_types = AppointmentType.objects.all()
    doctors = User.objects.filter(role='doctor', is_active=True)
    rooms = Room.objects.all()
    
    context = {
        'patient': patient,
        'appointment_types': appointment_types,
        'doctors': doctors,
        'rooms': rooms,
    }
    return render(request, 'patients/schedule_appointment.html', context)


@login_required
def appointments_list_view(request):
    """Lista de citas"""
    appointments = Appointment.objects.select_related(
        'patient__user', 'appointment_type', 'doctor'
    ).order_by('-start_time')
    
    # Filtros
    date_filter = request.GET.get('date')
    status_filter = request.GET.get('status')
    
    if date_filter:
        try:
            filter_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
            appointments = appointments.filter(start_time__date=filter_date)
        except ValueError:
            pass
    
    if status_filter:
        appointments = appointments.filter(status=status_filter)
    
    context = {
        'appointments': appointments[:50],  # Límite de 50 para performance
        'date_filter': date_filter,
        'status_filter': status_filter,
    }
    return render(request, 'appointments/list.html', context)


@login_required
def appointment_detail_view(request, appointment_id):
    """Detalle de cita"""
    appointment = get_object_or_404(
        Appointment.objects.select_related('patient__user', 'appointment_type', 'doctor'),
        id=appointment_id
    )
    
    context = {
        'appointment': appointment,
    }
    return render(request, 'appointments/detail.html', context)


@login_required
def medical_records_list_view(request):
    """Lista de expedientes médicos"""
    records = MedicalRecord.objects.select_related('patient__user').all()
    
    search = request.GET.get('search', '')
    if search:
        records = records.filter(
            patient__user__first_name__icontains=search
        ) | records.filter(
            patient__user__last_name__icontains=search
        )
    
    context = {
        'records': records,
        'search': search,
    }
    return render(request, 'medical_records/list.html', context)


@login_required
def medical_record_detail_view(request, record_id):
    """Detalle de expediente médico"""
    record = get_object_or_404(
        MedicalRecord.objects.select_related('patient__user'),
        id=record_id
    )
    
    # Obtener odontogramas y consentimientos
    odontograms = record.odontograms.all().order_by('-date_created')[:5]
    consents = record.consents.all().order_by('-created_date')[:10]
    attachments = record.attachments.all().order_by('-created_at')[:10]
    
    context = {
        'record': record,
        'odontograms': odontograms,
        'consents': consents,
        'attachments': attachments,
    }
    return render(request, 'medical_records/detail.html', context)


# Vistas de creación simples (placeholder para futuro desarrollo)
@login_required
def patients_create_view(request):
    """Crear nuevo paciente - placeholder"""
    messages.info(request, 'Funcionalidad de creación en desarrollo. Use el panel de administración.')
    return redirect('/admin/patients/patient/add/')


@login_required
def appointments_create_view(request):
    """Crear nueva cita - placeholder"""
    messages.info(request, 'Funcionalidad de creación en desarrollo. Use el panel de administración.')
    return redirect('/admin/appointments/appointment/add/')