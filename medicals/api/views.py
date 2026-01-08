from django.utils import timezone
from rest_framework import generics, permissions, status, filters
from medicals.api.permissions import IsDoctorOrNurse, IsDoctorOrNurseOrPharmacist, IsPharmacist, IsDoctorOrNurseOrPharmacistOrLabAttendant, IsDoctor, IsDoctorOrLabAttendant, IsLabAttendant
from medicals.api.serializers import ConsultationSerializer, VitalsSerializer, AppointmentSerializer, AppointmentUpdateSerializer, DrugSerializer, PrescriptionSerializer, DrugStockActionSerializer, UpdatePrescriptionSerializer, LabTestSerializer, LabTestRequestSerializer, LabTestRequestUpdateSerializer, LabOrderSerializer, LabOrderUpdateSerializer
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from medicals.models import Consultation, Vitals, Appointment, Drug, Prescription, LabTest, LabTestRequest, TestRequestStatus, LabOrder


class ConsultationView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated, IsDoctorOrNurse]
    serializer_class = ConsultationSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ["patient", "medical_personnel",]
    search_fields = ["patient__username", "medical_personnel__email", "medical_personnel__first_name", "medical_personnel__last_name", "notes"]
    
    
    def get_queryset(self):
        return Consultation.objects.all()
    
    
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class VitalsView(generics.ListCreateAPIView):
    
    permission_classes = [permissions.IsAuthenticated, IsDoctorOrNurse]
    serializer_class = VitalsSerializer
    queryset = Vitals.objects.all()

    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = [
        "patient",
        "recorded_by",
    ]

    # Search by related user fields
    search_fields = [
        "patient__username",
        "patient__first_name",
        "patient__last_name",
        "recorded_by__username",
        "recorded_by__first_name",
        "recorded_by__last_name",
    ]

    # Optional ordering
    ordering_fields = ["recorded_at", "systolic_bp", "heart_rate"]
    ordering = ["-recorded_at"]
    

    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)

class AppointmentView(generics.ListCreateAPIView):
    queryset = Appointment.objects.all().order_by("-created_at")
    serializer_class = AppointmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]

    filterset_fields = ["patient", "appointment_type", "date"]
    search_fields = [
        "patient__username",
        "patient__first_name",
        "patient__last_name",
        "reason",
    ]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
        

class AppointmentRetrieveUpdateView(generics.RetrieveUpdateAPIView):
    serializer_class = AppointmentSerializer
    permission_classes = [permissions.IsAuthenticated, IsDoctorOrNurse]
    
    
    
    def get_object(self):
        appointment_id = self.kwargs.get("appointment_id")
        return Appointment.objects.get(id=appointment_id)
    
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    def put(self, request, *args, **kwargs):
        self.serializer_class = AppointmentUpdateSerializer
        return super().put(request, *args, **kwargs)


class DrugListView(generics.ListCreateAPIView):
    queryset = Drug.objects.all().order_by("name")
    serializer_class = DrugSerializer
    permission_classes = [permissions.IsAuthenticated, IsDoctorOrNurseOrPharmacist]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]

    filterset_fields = ["name", "category"]
    search_fields = [
        "name",
        "generic_name",
        "category",
    ]
    

class PrescriptionListCreateView(generics.ListCreateAPIView):
    queryset = Prescription.objects.all().order_by("-created_at")
    serializer_class = PrescriptionSerializer
    permission_classes = [permissions.IsAuthenticated, IsDoctorOrNurseOrPharmacist]

    filter_backends = [DjangoFilterBackend,  filters.SearchFilter]
    filterset_fields = ["prescriber_for", "status"]
    search_fields = [
        "prescriber_for__username",
        "prescriber_for__first_name",
        "prescriber_for__last_name",
    ]
    

class PrescriptionDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = UpdatePrescriptionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return Prescription.objects.get(id=self.kwargs.get("prescription_id"))

    def get_serializer_class(self):
        if self.request.method in ["PUT", "PATCH"]:
            return UpdatePrescriptionSerializer
        return PrescriptionSerializer

class DrugRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [permissions.IsAuthenticated, IsDoctorOrNurseOrPharmacist]

    def get_serializer_class(self):
        if self.request.method in ["PUT", "PATCH"]:
            if "action" in self.request.data and "amount" in self.request.data:
                return DrugStockActionSerializer
        
        return DrugSerializer
    
    def get_object(self): 
        return Drug.objects.get(id=self.kwargs.get("drug_id"))


class LabTestListCreateView(generics.ListCreateAPIView):
    queryset = LabTest.objects.all().order_by("-created_at")
    serializer_class = LabTestSerializer
    permission_classes = [permissions.IsAuthenticated, IsDoctorOrLabAttendant]
    
    
class LabTestRequestListCreateView(generics.ListCreateAPIView):
    queryset = LabTestRequest.objects.all().order_by("-created_at")
    serializer_class = LabTestRequestSerializer
    permission_classes = [permissions.IsAuthenticated, IsDoctorOrLabAttendant]
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter
    ]

    # exact match / filtering
    filterset_fields = [
        "status",
        "patient",
        "doctor",
        "test"
    ]

    # text search fields
    search_fields = [
        "notes",
        "patient__first_name",
        "patient__last_name",
        "patient__username", 
        "doctor__first_name",
        "doctor__last_name",
        "test__name"
    ]




class LabTestRequestDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [permissions.IsAuthenticated, IsDoctorOrLabAttendant]

    def get_serializer_class(self):
        if self.request.method in ['PATCH', 'PUT']:
            return LabTestRequestUpdateSerializer
        return LabTestRequestSerializer

    def get_object(self):
        # safely get the LabTestRequest by id from URL kwarg
        return generics.get_object_or_404(
            LabTestRequest,
            id=self.kwargs.get("lab_test_request_id")
        )

    def perform_update(self, serializer):
        instance = serializer.instance
        new_status = serializer.validated_data.get("status", instance.status)

        # Automatically set acknowledgment if status is changed to Acknowledged
        if new_status == TestRequestStatus.ACKNOWLEDGED and instance.acknowledged_by is None:
            serializer.save(
                acknowledged_by=self.request.user,
                acknowledged_at=timezone.now()
            )
        else:
            serializer.save()


class LabOrderListCreateView(generics.CreateAPIView):
    serializer_class = LabOrderSerializer
    permission_classes = [permissions.IsAuthenticated,  IsDoctorOrLabAttendant]
 
    
    
class LabOrderView(generics.RetrieveUpdateAPIView):
    queryset = LabOrder.objects.all()
    serializer_class = LabOrderUpdateSerializer
    permission_classes = [permissions.IsAuthenticated, IsLabAttendant]
    
    def get_object(self):
        return generics.get_object_or_404(
            LabOrder,
            id=self.kwargs.get("lab_order_id")
        )

