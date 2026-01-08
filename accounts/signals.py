# signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.contenttypes.models import ContentType
from bot.models import MedicalVectorEmbedding
from accounts.models import User, MedicalHistory

from medicals.embedding_service.embedding import EmbeddingService
from medicals.embedding_service.manager import EmbeddingManager

embedding_service = EmbeddingService()
embedding_manager = EmbeddingManager(embedding_service)

@receiver(post_save, sender=User)
def update_user_embedding(sender, instance, created, **kwargs):
    """
    Triggered after a User instance is saved.
    Updates or creates the embedding for this user.
    """
    embedding_manager.generate_or_update_embedding(instance)

@receiver(post_save, sender=MedicalHistory)
def update_medical_history_embedding(sender, instance, created, **kwargs):
    """
    Triggered after a MedicalHistory instance is saved.
    Updates or creates the embedding for this record.
    """
    embedding_manager.generate_or_update_embedding(instance)
