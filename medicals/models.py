from django.db import models
from django.db.models import Q

from accounts.models import User, RoleChoices

class PrescriptionStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    DISPENSED = "dispensed", "Dispensed"
    CANCELLED = "cancelled", "Cancelled"    

class SampleStatus(models.TextChoices):
    COLLECTED = 'Collected', 'Collected'
    IN_PROCESS = 'In Process', 'In Process'
    COMPLETED = 'Completed', 'Completed'
    CANCELLED = 'Cancelled', 'Cancelled'

class TestRequestStatus(models.TextChoices):
    REQUESTED = "Requested", "Requested"
    ACKNOWLEDGED = "Acknowledged", "Acknowledged"
    CANCELLED = "Cancelled", "Cancelled"

class LabOrderStatus(models.TextChoices):
    SAMPLE_COLLECTED = "Sample Collected", "Sample Collected"
    IN_ANALYSIS = "In Analysis", "In Analysis"
    RESULT_READY = "Result Ready", "Result Ready"
    REVIEWED = "Reviewed", "Reviewed"
    CANCELLED = "Cancelled", "Cancelled"

class Consultation(models.Model):
    medical_personnel = models.ForeignKey(User, on_delete=models.PROTECT, related_name="personnel_consultations")
    patient = models.ForeignKey(User, on_delete=models.PROTECT, related_name="consultations") 
    diagnosis = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Vitals(models.Model):
    patient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="vitals",
        help_text="Patient this vital record belongs to",
        limit_choices_to={"role__in": [RoleChoices.PATIENT]}
    )

    recorded_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="taken_vitals",
        help_text="Medical personnel who took and recorded this vital reading",
        limit_choices_to={"role__in": [RoleChoices.NURSE]}
    )

    systolic_bp = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        help_text="Systolic blood pressure value in mmHg"
    )

    diastolic_bp = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        help_text="Diastolic blood pressure value in mmHg"
    )

    heart_rate = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        help_text="Heart rate value in beats per minute"
    )

    temperature = models.DecimalField(
        max_digits=4,
        decimal_places=1,
        null=True,
        blank=True,
        help_text="Body temperature in degrees Celsius"
    )

    respiratory_rate = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        help_text="Respiratory rate in breaths per minute"
    )

    spo2 = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        help_text="Oxygen saturation percentage"
    )

    recorded_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Date and time this vital record was created"
    )

    def __str__(self):
        return f"Vitals for {self.patient} at {self.recorded_at}"


class Appointment(models.Model):
    APPOINTMENT_TYPES = (
        ("in_person", "In-person Visit"),
        ("virtual", "Virtual Consultation"),
        ("follow_up", "Follow-up Visit"),
    )
    STATUS_CHOICES = (
        ("scheduled", "Scheduled"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
        ("missed", "Missed"),
        ("rescheduled", "Rescheduled"),
    )


    patient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="appointments",
        help_text="Patient the appointment is scheduled for",
        limit_choices_to={"role": RoleChoices.PATIENT}
    )

    date = models.DateField(
        help_text="Scheduled appointment date"
    )

    time = models.TimeField(
        help_text="Scheduled appointment time"
    )

    appointment_type = models.CharField(
        max_length=20,
        choices=APPOINTMENT_TYPES,
        default="in_person",
        help_text="Type of appointment"
    )
    
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="scheduled",
        help_text="Current appointment status"
    )


    reason = models.TextField(
        null=True,
        blank=True,
        help_text="Brief reason for the visit or consultation"
    )

    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_appointments",
        help_text="Medical staff who scheduled the appointment",
        limit_choices_to={"role": [RoleChoices.DOCTOR]}
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Date and time the appointment was created"
    )

    def __str__(self):
        return f"Appointment for {self.patient} on {self.date} at {self.time}"


class Drug(models.Model):
    CATEGORY_CHOICES = (
        ("tablet", "Tablet"),
        ("capsule", "Capsule"),
        ("syrup", "Syrup"),
        ("injection", "Injection"),
        ("ointment", "Ointment"),
        ("others", "Others"),
    )

    name = models.CharField(
        max_length=150,
        help_text="Name of the drug or medication"
    )

    generic_name = models.CharField(
        max_length=150,
        null=True,
        blank=True,
        help_text="Generic/active ingredient name of the drug"
    )

    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default="tablet",
        help_text="Form or category of the drug"
    )

    batch_number = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        help_text="Manufacturer batch number for tracking"
    )

    quantity_in_stock = models.PositiveIntegerField(
        default=0,
        help_text="Current quantity of the drug available in stock"
    )

    expiry_date = models.DateField(
        null=True,
        blank=True,
        help_text="Expiry date of the drug batch"
    )

    supplier = models.CharField(
        max_length=150,
        null=True,
        blank=True,
        help_text="Name of the supplier or pharmacy source"
    )

    price_per_unit = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Cost per unit of the drug"
    )

    date_added = models.DateTimeField(
        auto_now_add=True,
        help_text="Date and time the drug was added to inventory"
    )

    last_updated = models.DateTimeField(
        auto_now=True,
        help_text="Last time inventory record was updated"
    )

    def __str__(self):
        return f"{self.name} ({self.quantity_in_stock}"


class Prescription(models.Model):
    drug = models.ForeignKey(
        Drug,
        on_delete=models.CASCADE,
        related_name="prescriptions",
        help_text="Drug being prescribed"
    )
    prescriber = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="given_prescriptions",
        help_text="Medical personnel who prescribed the drug",
        limit_choices_to={"role": [RoleChoices.DOCTOR]}
    )
    prescriber_for = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="received_prescriptions",
        help_text="Patient for whom the drug is prescribed",
        limit_choices_to={"role__in": [RoleChoices.PATIENT]}
    )
    dosage = models.CharField(
        max_length=100,
        help_text="Dosage instructions for the prescribed drug"
    )
    frequency = models.CharField(
        max_length=100,
        help_text="Frequency of administration for the prescribed drug"
    )
    duration = models.CharField(
        max_length=100,
        help_text="Duration for which the drug is to be taken"
    )
    notes = models.TextField(
        null=True,
        blank=True,
        help_text="Additional notes regarding the prescription"
    )
    issued_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="issued_prescriptions",
        help_text="Pharmacist or medical personnel who issued the prescription",
        limit_choices_to={"role":RoleChoices.PHARAMACIST}
    )
    status = models.CharField(
        max_length=50,
        choices=PrescriptionStatus.choices,
        default=PrescriptionStatus.PENDING,
        help_text="Current status of the prescription (e.g., active, completed)"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Date and time the prescription was created"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Last time the prescription record was updated"
    )   
    

class LabTest(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=10, unique=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.code})"
    

class LabTestRequest(models.Model):
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name="lab_test_requests",         limit_choices_to={"role": RoleChoices.PATIENT})
    doctor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="issued_requests",         limit_choices_to={"role__in": [RoleChoices.DOCTOR]})
    test = models.ForeignKey(LabTest, on_delete=models.CASCADE)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=20,
        choices=TestRequestStatus.choices,
        default=TestRequestStatus.REQUESTED
    )
    acknowledged_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="acknowledged_lab_requests",
        limit_choices_to={"role": RoleChoices.PHARAMACIST}
    )
    acknowledged_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Request {self.id} - {self.test.name} for {self.patient}"

class LabOrder(models.Model):
    request = models.OneToOneField(LabTestRequest, on_delete=models.CASCADE, related_name="order")
    attendant = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="assigned_lab_orders",    limit_choices_to={'role': RoleChoices.LAB_ATTENDANT})
    status = models.CharField(
        max_length=20,
        choices=LabOrderStatus.choices,
        default=LabOrderStatus.SAMPLE_COLLECTED
    )
    result_content = models.TextField(blank=True, null=True)
    result_file = models.FileField(upload_to="lab_results/", blank=True, null=True)
    result_uploaded_at = models.DateTimeField(blank=True, null=True)
    collected_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order {self.id} - {self.request.test.name} for {self.request.patient}"
    
