from rest_framework import generics, permissions, status, filters
from accounts.api.serializers import LoginSerializer, StaffSerializer, PatientSerializer, MedicalHistorySerializer
from rest_framework.response import Response
from accounts.api.permissions import IsAdminUser
from medicals.api.permissions import IsDoctorOrNurseOrPharmacist
from accounts.models import RoleChoices, User, MedicalHistory
from django_filters.rest_framework import DjangoFilterBackend


class LoginAPIView(generics.GenericAPIView):
    serializer_class = LoginSerializer
    permission_classes = [permissions.AllowAny,]
    
    def post(self, request, *args, **kwargs):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class StaffAccountView(generics.ListCreateAPIView):
    serializer_class = StaffSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminUser]
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ["username", "first_name", "last_name", "email"]
    filterset_fields = ["role"]
    
    def get_queryset(self):
        return User.objects.exclude(role__in=[RoleChoices.PATIENT]).order_by("date_joined")

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class PatientView(generics.ListCreateAPIView):
    serializer_class = PatientSerializer
    permission_classes = [permissions.IsAuthenticated, IsDoctorOrNurseOrPharmacist]
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ["username", "first_name", "last_name", "email"]
    def get_queryset(self):
        return User.objects.filter(role=RoleChoices.PATIENT)
    
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)

class PatientDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = PatientSerializer
    permission_classes = [permissions.IsAuthenticated, IsDoctorOrNurseOrPharmacist]
    
    def get_object(self):
        return generics.get_object_or_404(User, id=self.kwargs["patient_id"], role=RoleChoices.PATIENT)
    

class MedicalHistoryView(generics.ListCreateAPIView):
    serializer_class = MedicalHistorySerializer
    permission_classes = [permissions.IsAuthenticated, IsDoctorOrNurseOrPharmacist]

    def get_queryset(self):
        return MedicalHistory.objects.filter(patient_id=self.kwargs["patient_id"])

    def perform_create(self, serializer):
        patient = User.objects.get(id=self.kwargs["patient_id"])
        serializer.save(patient=patient, recorded_by=self.request.user)

class MedicalHistoryRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = MedicalHistorySerializer
    permission_classes = [permissions.IsAuthenticated, IsDoctorOrNurseOrPharmacist]
    
    def get_object(self):
        return generics.get_object_or_404(MedicalHistory, id=self.kwargs["medical_history_id"])
    
    def perform_update(self, serializer):
        serializer.save(recorded_by=self.request.user)  