from datetime import date
from accounts.models import User
from medicals.models import Appointment
class ModelEmbeddingConverter:
    @staticmethod
    def user_to_text(user):
        parts = [
            f"Model : USER",
            # f"ID: {user.id}",
            f"Patient ID: {user.username}",
            f"Name: {user.get_full_name() or user.username}",
            f"Email: {user.email}" if user.email else "",
            f"Role: {user.get_role_display()}" if getattr(user, 'role', None) else "",
            f"Gender: {user.get_gender_display()}" if getattr(user, 'gender', None) else "",
            f"Age: {ModelEmbeddingConverter._calculate_age(user.date_of_birth)}" if getattr(user, 'date_of_birth', None) else "",
            f"Blood Group: {user.get_blood_group_display()}" if getattr(user, 'blood_group', None) else "",
            f"Location: {user.city}, {user.state}" if getattr(user, 'city', None) and getattr(user, 'state', None) else "",
            f"Phone: {user.phone_number}" if getattr(user, 'phone_number', None) else "",
            f"Emergency Contact: {user.emergency_contact_name} ({user.emergency_contact_number})" if getattr(user, 'emergency_contact_name', None) else "",
            f"Allergies: {', '.join(user.allergies)}" if getattr(user, 'allergies', None) else "",
            f"Medical History: {user.medical_history}" if getattr(user, 'medical_history', None) else "",
            f"Active: {'Yes' if user.is_active else 'No'}",
            f"Joined: {user.date_joined.strftime('%Y-%m-%d')}",
        ]
        return " | ".join(filter(None, parts))

    @staticmethod
    def consultation_to_text(consultation):
        parts = [
            f"ID: {consultation.id}",
            f"Consultation Date: {consultation.created_at.strftime('%Y-%m-%d %H:%M')}",
            f"Patient: {consultation.patient.get_full_name() or consultation.patient.username} (ID: {consultation.patient_id})",
            f"Medical Personnel: {consultation.medical_personnel.get_full_name() or consultation.medical_personnel.username} (ID: {consultation.medical_personnel_id})",
            f"Diagnosis: {consultation.diagnosis}",
        ]
        return " | ".join(parts)

    @staticmethod
    def vitals_to_text(vitals):
        parts = [
            f"ID: {vitals.id}",
            f"Patient: {vitals.patient.get_full_name() or vitals.patient.username} (ID: {vitals.patient_id})",
            f"Recorded: {vitals.recorded_at.strftime('%Y-%m-%d %H:%M')}",
            f"Recorded By: {vitals.recorded_by.get_full_name() if vitals.recorded_by else 'N/A'}",
            f"Blood Pressure: {vitals.systolic_bp}/{vitals.diastolic_bp} mmHg" if getattr(vitals, 'systolic_bp', None) else "",
            f"Heart Rate: {vitals.heart_rate} bpm" if getattr(vitals, 'heart_rate', None) else "",
            f"Temperature: {vitals.temperature}°C" if getattr(vitals, 'temperature', None) else "",
            f"Respiratory Rate: {vitals.respiratory_rate} breaths/min" if getattr(vitals, 'respiratory_rate', None) else "",
            f"SpO2: {vitals.spo2}%" if getattr(vitals, 'spo2', None) else "",
            f"Recorded At: {vitals.recorded_at.strftime('%Y-%m-%d %H:%M')}",
        ]
        return " | ".join(filter(None, parts))

    @staticmethod
    def appointment_to_text(appointment):
        parts = [
            f"Appointment for: {appointment.patient.get_full_name() or appointment.patient.username}",
            f"Patient's username or Hospital's ID:{appointment.patient.username}",
            f"Date & Time: {appointment.date} at {appointment.time}",
            f"Type: {appointment.get_appointment_type_display()}",
            f"Status: {appointment.get_status_display()}",
            f"Reason: {appointment.reason}" if getattr(appointment, 'reason', None) else "",
            f"Appointment with or Created By personel: {appointment.created_by.first_name} {appointment.created_by.last_name} ({appointment.created_by.email})" \
            if getattr(appointment, 'created_by', None) else "Appointment with: N/A",
            f"Created At: {appointment.created_at.strftime('%Y-%m-%d %H:%M')}",
        ]
        return " | ".join(filter(None, parts))

    @staticmethod
    def drug_to_text(drug):
        parts = [
            f"ID: {drug.id}",
            f"Drug Name: {drug.name}",
            f"Generic Name: {drug.generic_name}" if getattr(drug, 'generic_name', None) else "",
            f"Category: {drug.get_category_display()}",
            f"Stock Quantity: {drug.quantity_in_stock} units",
            f"Price: ${drug.price_per_unit}/unit" if getattr(drug, 'price_per_unit', None) else "",
            f"Batch: {drug.batch_number}" if getattr(drug, 'batch_number', None) else "",
            f"Expiry: {drug.expiry_date}" if getattr(drug, 'expiry_date', None) else "",
            f"Supplier: {drug.supplier}" if getattr(drug, 'supplier', None) else "",
        ]
        return " | ".join(filter(None, parts))

    @staticmethod
    def medical_history_to_text(history):
        parts = [
            f"Patient: {history.patient.get_full_name() or history.patient.username}",
            f"Diagnosis: {history.diagnosis}",
            f"Symptoms: {history.symptoms}",
            f"Treatment Plan: {history.treatment_plan}",
            f"Date Diagnosed: {history.date_diagnosed}",
            f"Is Chronic: {'Yes' if history.is_chronic else 'No'}",
            f"Recorded By: {history.recorded_by.get_full_name()} ({history.recorded_by.username}, {history.recorded_by.email}, {history.recorded_by.get_role_display()})" if history.recorded_by else "Recorded By: N/A",
            f"Created: {history.created_at.strftime('%Y-%m-%d')}",
        ]
        return " | ".join(filter(None, parts))

    @staticmethod
    def prescription_to_text(prescription):
        parts = [
            f"ID: {prescription.id}",
            f"Drug: {prescription.drug.name} (ID: {prescription.drug_id})",
            f"Patient: {prescription.prescriber_for.get_full_name() or prescription.prescriber_for.username} (ID: {prescription.prescriber_for_id})",
            f"Prescribed By: {prescription.prescriber.get_full_name() or prescription.prescriber.username} (ID: {prescription.prescriber_id})",
            f"Dosage: {prescription.dosage}",
            f"Frequency: {prescription.frequency}",
            f"Duration: {prescription.duration}",
            f"Status: {prescription.get_status_display()}",
            f"Notes: {prescription.notes}" if getattr(prescription, 'notes', None) else "",
            f"Issued By: {prescription.issued_by.get_full_name() if getattr(prescription, 'issued_by', None) else 'Pending'}",
            f"Created: {prescription.created_at.strftime('%Y-%m-%d')}",
        ]
        return " | ".join(filter(None, parts))

    @staticmethod
    def lab_test_request_to_text(request):
        parts = [
            f"Patient: {request.patient.get_full_name() or request.patient.username} (ID: {request.patient_id})",
            f"Test: {request.test.name} (Code: {request.test.code})",
            f"Doctor: {request.doctor.get_full_name() or request.doctor.username}" if request.doctor else "Doctor: N/A",
            f"Status: {request.get_status_display()}",
            f"Notes: {request.notes}" if request.notes else "",
            f"Created At: {request.created_at.strftime('%Y-%m-%d %H:%M')}",
            f"Acknowledged By: {request.acknowledged_by.get_full_name()}" if request.acknowledged_by else "Acknowledged: No",
        ]
        return " | ".join(filter(None, parts))

    @staticmethod
    def lab_order_to_text(order):
        parts = [
            f"Patient: {order.request.patient.get_full_name() or order.request.patient.username} (ID: {order.request.patient_id})",
            f"Test: {order.request.test.name}",
            f"Status: {order.get_status_display()}",
            f"Attendant: {order.attendant.get_full_name()}" if order.attendant else "Attendant: Pending",
            f"Result Content: {order.result_content}" if order.result_content else "",
            f"Collected At: {order.collected_at.strftime('%Y-%m-%d %H:%M')}" if order.collected_at else "",
            f"Result Uploaded At: {order.result_uploaded_at.strftime('%Y-%m-%d %H:%M')}" if order.result_uploaded_at else "",
        ]
        return " | ".join(filter(None, parts))

    @staticmethod
    def lab_test_to_text(test):
        parts = [
            f"ID: {test.id}",
            f"Test Name: {test.name}",
            f"Code: {test.code}",
            f"Description: {test.description}" if test.description else "",
            f"Price: {test.price}",
            f"Created At: {test.created_at.strftime('%Y-%m-%d %H:%M')}",
        ]
        return " | ".join(filter(None, parts))

    @staticmethod
    def _calculate_age(birth_date: date) -> int:
        today = date.today()
        return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
