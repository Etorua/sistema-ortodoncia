"""
Permisos personalizados para la API
"""
from rest_framework import permissions


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Permiso personalizado que permite editar solo al propietario
    """
    
    def has_object_permission(self, request, view, obj):
        # Permisos de lectura para cualquier request
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Permisos de escritura solo para el propietario
        return obj.owner == request.user


class IsPatientOrDoctor(permissions.BasePermission):
    """
    Permiso para pacientes y doctores
    """
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            (request.user.role in ['patient', 'doctor', 'admin'])
        )


class IsDoctorOrAdmin(permissions.BasePermission):
    """
    Permiso solo para doctores y administradores
    """
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role in ['doctor', 'admin']
        )


class IsAdminOnly(permissions.BasePermission):
    """
    Permiso solo para administradores
    """
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role == 'admin'
        )


class IsReceptionistOrAbove(permissions.BasePermission):
    """
    Permiso para recepcionistas, doctores y administradores
    """
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role in ['receptionist', 'doctor', 'admin']
        )