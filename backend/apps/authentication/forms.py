from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _
from .models import User


# Validador más flexible para nombres de usuario
flexible_username_validator = RegexValidator(
    regex=r'^[\w.@+\-\s]+$',
    message=_('Introduzca un nombre de usuario válido. Este valor puede contener letras, números, espacios y los caracteres @/./+/-/_'),
    flags=0
)


class CustomUserCreationForm(UserCreationForm):
    """Formulario personalizado para crear usuarios con validación más flexible"""
    
    username = forms.CharField(
        label=_('Nombre de usuario'),
        max_length=150,
        validators=[flexible_username_validator],
        help_text=_('Requerido. 150 caracteres o menos. Letras, números, espacios y @/./+/-/_ únicamente.'),
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    
    email = forms.EmailField(
        label=_('Correo electrónico'),
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    
    first_name = forms.CharField(
        label=_('Nombre'),
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    
    last_name = forms.CharField(
        label=_('Apellido'),
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'role')


class CustomUserChangeForm(UserChangeForm):
    """Formulario personalizado para editar usuarios"""
    
    username = forms.CharField(
        label=_('Nombre de usuario'),
        max_length=150,
        validators=[flexible_username_validator],
        help_text=_('Requerido. 150 caracteres o menos. Letras, números, espacios y @/./+/-/_ únicamente.'),
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    
    class Meta:
        model = User
        fields = '__all__'