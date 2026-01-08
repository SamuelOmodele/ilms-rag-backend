from accounts.api.views import LoginAPIView, StaffAccountView, PatientView, PatientDetailView, MedicalHistoryView, MedicalHistoryRetrieveUpdateDestroyAPIView   
from django.urls import path

urlpatterns = [
    path("login/", LoginAPIView.as_view(), name="login") ,
    path("staff-accounts/", StaffAccountView.as_view(), name="staff-accounts"),
    path("patients/", PatientView.as_view(), name="patients"),
    
    path("patients/<int:patient_id>/", PatientDetailView.as_view(), name="patient"),
    path("patients/<int:patient_id>/medical-history/", MedicalHistoryView.as_view(), name="patient-medical-history"),
    path("patients/medical-history/<int:medical_history_id>/", MedicalHistoryRetrieveUpdateDestroyAPIView.as_view(), name="medical-history"),
]