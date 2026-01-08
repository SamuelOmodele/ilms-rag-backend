from django.db.models.signals import post_save
from django.dispatch import receiver
from medicals.models import (
    Consultation, 
    Vitals, 
    Appointment, 
    Drug, 
    Prescription, 
    LabTest, 
    LabTestRequest, 
    LabOrder
)
from medicals.embedding_service.embedding import EmbeddingService
from medicals.embedding_service.manager import EmbeddingManager

embedding_service = EmbeddingService()
embedding_manager = EmbeddingManager(embedding_service)

@receiver(post_save, sender=Consultation)
@receiver(post_save, sender=Vitals)
@receiver(post_save, sender=Appointment)
@receiver(post_save, sender=Drug)
@receiver(post_save, sender=Prescription)
@receiver(post_save, sender=LabTest)
@receiver(post_save, sender=LabTestRequest)
@receiver(post_save, sender=LabOrder)
def update_medicals_embedding(sender, instance, created, **kwargs):
    """
    Triggered after a model instance in medicals app is saved.
    Updates or creates the embedding for this record.
    """
    embedding_manager.generate_or_update_embedding(instance)
