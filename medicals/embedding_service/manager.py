from django.contrib.contenttypes.models import ContentType
from bot.models import MedicalVectorEmbedding
from medicals.embedding_service.converters import ModelEmbeddingConverter
from medicals.embedding_service.embedding import EmbeddingService

class EmbeddingManager:
    MODEL_CONVERTERS = {
        'User': ModelEmbeddingConverter.user_to_text,
        'Consultation': ModelEmbeddingConverter.consultation_to_text,
        'Vitals': ModelEmbeddingConverter.vitals_to_text,
        'Appointment': ModelEmbeddingConverter.appointment_to_text,
        'Drug': ModelEmbeddingConverter.drug_to_text,
        'Prescription': ModelEmbeddingConverter.prescription_to_text,
        'MedicalHistory': ModelEmbeddingConverter.medical_history_to_text,
        'LabTestRequest': ModelEmbeddingConverter.lab_test_request_to_text,
        'LabOrder': ModelEmbeddingConverter.lab_order_to_text,
        'LabTest': ModelEmbeddingConverter.lab_test_to_text,
    }

    def __init__(self, embedding_service: EmbeddingService):
        self.embedding_service = embedding_service

    def generate_or_update_embedding(self, instance):
        model_name = instance.__class__.__name__
        if model_name not in self.MODEL_CONVERTERS:
            return
        converter = self.MODEL_CONVERTERS[model_name]
        text = converter(instance)
        embedding = self.embedding_service.get_embedding(text)
        content_type = ContentType.objects.get_for_model(instance)
        MedicalVectorEmbedding.objects.update_or_create(
            content_type=content_type,
            object_id=instance.pk,
            defaults={'embedding': embedding, 'chunk': text, 'model_name': model_name}
        )

    def delete_embedding(self, instance):
        content_type = ContentType.objects.get_for_model(instance)
        MedicalVectorEmbedding.objects.filter(content_type=content_type, object_id=instance.pk).delete()

    # def get_embedding(self, instance):
    #     return MedicalVectorEmbedding.get_for_instance(instance)
