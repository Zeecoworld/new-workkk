from fme.models import User
from rest_framework import permissions

class ExceptLearnerPermission(permissions.BasePermission):
    message = "Only Administrators, School Admin, Mentors, and Facilitators can log in to this system."

    def has_permission(self, request, view):
        # Allow OPTIONS requests (for pre-flight CORS requests)
        if request.method == 'OPTIONS':
            return True
            
        # Allow unauthenticated requests (they'll be handled by the view)
        if not request.user.is_authenticated:
            return True
            
        # Check if authenticated user has the right role
        return request.user.role in [
            User.Role.ADMIN,
            User.Role.MENTOR,
            User.Role.FACILITATOR,
            User.Role.SCHOOL_ADMIN
        ]
    
class AdministratorPermission(permissions.BasePermission):
    message = "Only Administrators"

    def has_permission(self, request, view):
        # Allow OPTIONS requests (for pre-flight CORS requests)
        if request.method == 'OPTIONS':
            return True
            
        # Allow unauthenticated requests (they'll be handled by the view)
        if not request.user.is_authenticated:
            return True
            
        # Check if authenticated user has the right role
        return request.user.role == User.Role.ADMIN and request.user.is_superuser
    
class OnlyAdminPermission(permissions.BasePermission):
    message = "Only Administrators and School Admin"

    def has_permission(self, request, view):
        # Allow OPTIONS requests (for pre-flight CORS requests)
        if request.method == 'OPTIONS':
            return True
            
        # Allow unauthenticated requests (they'll be handled by the view)
        if not request.user.is_authenticated:
            return True
            
        # Check if authenticated user has the right role
        return request.user.role in [
            User.Role.ADMIN,
            User.Role.SCHOOL_ADMIN
        ]
