import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser

class RoleChoices(models.TextChoices):
    DOCTOR = "Doctor", "Doctor"
    NURSE = "Nurse", "Nurse"
    LAB_ATTENDANT = "Lab Attendant", "Lab Attendant"
    PHARAMACIST = "Pharmacist", "Pharmacist"
    ADMIN = "Admin", "Admin"
    PATIENT = "Patient", "Patient"

class BloodGroupChoices(models.TextChoices):
    A_POS = "A+", "A+"
    A_NEG = "A-", "A-"
    B_POS = "B+", "B+"
    B_NEG = "B-", "B-"
    AB_POS = "AB+", "AB+"
    AB_NEG = "AB-", "AB-"
    O_POS = "O+", "O+"
    O_NEG = "O-", "O-"
class GenderChoices(models.TextChoices):
    MALE = "M", "Male"
    FEMALE = "F", "Female"

class User(AbstractUser):
    email = models.EmailField(null=True, blank=True, unique=True)
    role = models.CharField(max_length=20, choices=RoleChoices.choices, null=True, blank=True)
    phone_number = models.CharField(max_length=15, null=True, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    blood_group = models.CharField(max_length=5, choices=BloodGroupChoices.choices, null=True, blank=True)
    city = models.CharField(max_length=100, null=True, blank=True)
    gender = models.CharField(max_length=10, choices=GenderChoices.choices)
    address = models.TextField(null=True, blank=True)
    state = models.CharField(max_length=100, null=True, blank=True)
    zip_code = models.CharField(max_length=10, null=True, blank=True)
    emergency_contact_name = models.CharField(max_length=100, null=True, blank=True)
    emergency_contact_number = models.CharField(max_length=15, null=True, blank=True)
    allergies = models.JSONField(default=list, null=True, blank=True)
    medical_history = models.TextField(null=True, blank=True)
    
    
    def save(self, *args, **kwargs):
        if self.role == RoleChoices.PATIENT and not self.username:
            self.username = self.generate_patient_username()
        super().save(*args, **kwargs)
        
    def generate_patient_username(self):
        return f"PAT{uuid.uuid4().hex[:12].upper()}"


class MedicalHistory(models.Model):
    patient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='medical_histories',
        limit_choices_to={'role': 'PATIENT'}
    )
    diagnosis = models.CharField(max_length=255, help_text="The clinical condition identified.")
    symptoms = models.TextField(blank=True, null=True)
    treatment_plan = models.TextField(blank=True, null=True)
    date_diagnosed = models.DateField()
    is_chronic = models.BooleanField(default=False)

    recorded_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='recorded_histories',
        limit_choices_to={'role__in': [RoleChoices.DOCTOR, RoleChoices.NURSE]}
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Medical Histories"
        ordering = ['-date_diagnosed']
        indexes = [
            models.Index(fields=['patient']),
            models.Index(fields=['date_diagnosed']),
        ]

    def __str__(self):
        name = getattr(self.patient, "get_full_name", None)
        display_name = self.patient.get_full_name() if callable(name) else self.patient.username
        return f"{display_name} - {self.diagnosis} ({self.date_diagnosed})"
