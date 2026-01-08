from rest_framework.permissions import BasePermission
from accounts.models import RoleChoices



class IsDoctor(BasePermission):
    """
    Allows access only to doctor.
    """

    def has_permission(self, request, view):
        return bool(request.user and request.user.role in [RoleChoices.DOCTOR])
        # return bool(request.user and request.user.is_superuser)


class IsDoctorOrNurse(BasePermission):
    """
    Allows access only to doctor and nurse users.
    """

    def has_permission(self, request, view):
        return bool(request.user and request.user.role in [RoleChoices.DOCTOR, RoleChoices.NURSE])
        # return bool(request.user and request.user.is_superuser)
        

class IsDoctorOrNurseOrPharmacist(BasePermission):
    """
    Allows access only to doctor, nurse, and pharmacist users.
    """

    def has_permission(self, request, view):
        return bool(request.user and request.user.role in [RoleChoices.DOCTOR, RoleChoices.NURSE, RoleChoices.PHARAMACIST, RoleChoices.ADMIN])
        # return bool(request.user and request.user.is_superuser)


class IsDoctorOrLabAttendant(BasePermission):
    """
    Allows access only to doctor, nurse, and pharmacist users.
    """

    def has_permission(self, request, view):
        return bool(request.user and request.user.role in [RoleChoices.DOCTOR, RoleChoices.LAB_ATTENDANT])
        # return bool(request.user and request.user.is_superuser)



class IsLabAttendant(BasePermission):
    """
    Allows access only to doctor, nurse, and pharmacist users.
    """

    def has_permission(self, request, view):
        return bool(request.user and request.user.role in [RoleChoices.LAB_ATTENDANT])
        # return bool(request.user and request.user.is_superuser)


class IsPharmacist(BasePermission):
    """
    Allows access only to pharmacist users.
    """
    def has_object_permission(self, request, view, obj):
        return bool(request.user and request.user.role in [RoleChoices.PHARAMACIST])

class IsDoctorOrNurseOrPharmacistOrLabAttendant(BasePermission):
    """
    Allows access only to doctor, nurse, and pharmacist users.
    """

    def has_permission(self, request, view):
        return bool(request.user and request.user.role in [RoleChoices.DOCTOR, RoleChoices.NURSE, RoleChoices.PHARAMACIST, RoleChoices.ADMIN, RoleChoices.LAB_ATTENDANT])
