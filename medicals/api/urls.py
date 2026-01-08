from django.urls import path, include
from medicals.api.views import ConsultationView, VitalsView, AppointmentView,AppointmentRetrieveUpdateView, DrugListView, PrescriptionListCreateView, DrugRetrieveUpdateDestroyView, PrescriptionDetailView, LabTestListCreateView, LabTestRequestListCreateView,    LabTestRequestDetailView, LabOrderListCreateView, LabOrderView

urlpatterns = [
    path('consultations/', ConsultationView.as_view(), name='consultations'),
    path('vitals/', VitalsView.as_view(), name='vitals'),
    path('appointments/', AppointmentView.as_view(), name='appointments'),
    path('appointments/<int:appointment_id>/', AppointmentRetrieveUpdateView.as_view(), name='appointment_detail'),
    path('drugs/', DrugListView.as_view(), name='drugs'),
    path('prescriptions/', PrescriptionListCreateView.as_view(), name='prescriptions'),
    path('drugs/<int:drug_id>/', DrugRetrieveUpdateDestroyView.as_view(), name='drug_detail'),
    path('prescriptions/<int:prescription_id>/', PrescriptionDetailView.as_view(), name='prescription_detail'), 
    path("lab-tests/", LabTestListCreateView.as_view(), name="lab_tests"),
    path("lab-test-requests/", LabTestRequestListCreateView.as_view(), name="lab-test-request-list-create"),
     path("lab-test-requests/<int:lab_test_request_id>/", LabTestRequestDetailView.as_view(), name="lab-test-request-detail"),
     path("lab-orders/", LabOrderListCreateView.as_view(), name="lab_orders"),
     path("lab_order/<int:lab_order_id>/", LabOrderView.as_view(), name="lab_order")
]
