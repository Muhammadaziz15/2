from rest_framework import permissions


class IsServiceOwnerOrAdmin(permissions.BasePermission):
    """
    Permission to allow only service owner or admin to edit/delete service
    """
    
    def has_object_permission(self, request, view, obj):
        # Allow GET, HEAD, OPTIONS for everyone
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Allow edit/delete for owner or admin
        return obj.owner == request.user or request.user.role == 'admin'


class IsSlotOwnerOrAdmin(permissions.BasePermission):
    """
    Permission to allow only slot owner (service owner) or admin to edit/delete slot
    """
    
    def has_object_permission(self, request, view, obj):
        # Allow GET, HEAD, OPTIONS for everyone
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Allow edit/delete for service owner or admin
        return obj.service.owner == request.user or request.user.role == 'admin'


class IsBookingOwnerOrAdmin(permissions.BasePermission):
    """
    Permission to allow only booking owner or admin to view/cancel booking
    """
    
    def has_object_permission(self, request, view, obj):
        # Allow only booking owner or admin
        return obj.user == request.user or request.user.role == 'admin'


class IsStaffOrAdmin(permissions.BasePermission):
    """
    Permission to allow only staff or admin users to create services/slots
    """
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role in ['staff', 'admin']


class IsAdminUser(permissions.BasePermission):
    """
    Permission to allow only admin users
    """
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'admin'
