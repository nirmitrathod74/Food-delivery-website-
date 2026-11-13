from rest_framework import permissions

class IsCustomer(permissions.BasePermission):
    """
    Allows access only to authenticated users who possess the CUSTOMER role.
    """
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        return request.user.has_role('CUSTOMER') or request.user.is_staff or request.user.is_superuser

class IsRestaurantOwner(permissions.BasePermission):
    """
    Allows access only to authenticated users with the RESTAURANT_OWNER role.
    """
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        return request.user.has_role('RESTAURANT_OWNER') or request.user.is_staff or request.user.is_superuser

class IsDeliveryPartner(permissions.BasePermission):
    """
    Allows access only to authenticated users with the DELIVERY_PARTNER role.
    """
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        return request.user.has_role('DELIVERY_PARTNER') or request.user.is_staff or request.user.is_superuser

class IsAdminUser(permissions.BasePermission):
    """
    Allows access only to authenticated administrators.
    """
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        return request.user.is_staff or request.user.is_superuser or request.user.has_role('ADMIN')

class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Object-level permission to only allow owners of an object or admins to edit/view it.
    """
    def has_object_permission(self, request, view, obj):
        if request.user.is_staff or request.user.is_superuser or request.user.has_role('ADMIN'):
            return True
        if hasattr(obj, 'owner'):
            return obj.owner == request.user
        if hasattr(obj, 'user'):
            return obj.user == request.user
        if hasattr(obj, 'customer'):
            return obj.customer == request.user
        return False
