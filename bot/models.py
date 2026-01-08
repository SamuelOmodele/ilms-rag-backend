import uuid
from django.db import models
from pgvector.django import VectorField, IvfflatIndex
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey

# Create your models here.


class VectorEmbedding(models.Model):
    chunk = models.TextField()
    model_name = models.CharField(max_length=25, null=True, blank=True)
    model_id = models.UUIDField(null=True, blank=True)
    embedding = VectorField(dimensions=768)
    created_at = models.DateTimeField(auto_now_add=True)

    
    class Meta:
        indexes = [
            IvfflatIndex(
                name="embedding_vector_idx",       # name of the index
                fields=["embedding"],              # which field to index
                lists=100,                         # number of cluster lists
                opclasses=["vector_cosine_ops"],   # similarity metric (cosine, l2, ip)
            ),
        ]




class LectureNote(models.Model):
    MEDIA_TYPES = (
        ("pdf", "PDF Document"),
        ("doc", "Word Document (.doc)"),
        ("docx", "Word Document (.docx)"),
        ("ppt", "PowerPoint (.ppt)"),
        ("pptx", "PowerPoint (.pptx)"),
        ("txt", "Text File (.txt)"),

        # Audio formats
        ("mp3", "Audio (.mp3)"),
        ("wav", "Audio (.wav)"),

        # Video formats
        ("mp4", "Video (.mp4)"),
        ("mkv", "Video (.mkv)"),

        # Images
        ("jpg", "Image (.jpg)"),
        ("jpeg", "Image (.jpeg)"),
        ("png", "Image (.png)"),

        ("other", "Other"),
    )
    
    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("processing", "Processing"),
        ("completed", "Completed"),
        ("failed", "Failed"),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lecturer_id = models.IntegerField()

    title = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)

    media_type = models.CharField(
        max_length=10,
        choices=MEDIA_TYPES,
        default="pdf",
        help_text="File type of the lecture material"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
        help_text="Tracks embedding status"
    )

    file = models.FileField(upload_to="lecture_notes/")

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class LectureVectorEmbedding(models.Model):
    lecture_note = models.ForeignKey(
        LectureNote,
        on_delete=models.CASCADE,
        related_name="embeddings",
        help_text="Lecture note this embedding belongs to"
    )

    chunk = models.TextField()
    model_name = models.CharField(max_length=25, null=True, blank=True)
    model_id = models.UUIDField(null=True, blank=True)

    embedding = VectorField(dimensions=768)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            IvfflatIndex(
                name="lecture_embedding_vector_idx",
                fields=["embedding"],
                lists=100,
                opclasses=["vector_cosine_ops"],
            ),
        ]

    def __str__(self):
        return f"Embedding for {self.lecture_note.title}"


class MedicalVectorEmbedding(models.Model):
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')

    chunk = models.TextField()  # supports multiple chunks per object
    embedding = VectorField(dimensions=768)

    model_name = models.CharField(max_length=100, db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['content_type', 'object_id']),
            models.Index(fields=['model_name']),

            IvfflatIndex(
                name="embedding_ivf_idx",
                fields=["embedding"],
                lists=100,
                opclasses=["vector_cosine_ops"],  # or vector_ip_ops
            ),
        ]

    def __str__(self):
        return f"{self.model_name} - {self.object_id}"


class Conversation(models.Model):
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='conversations')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Conversation with {self.user.username} at {self.created_at}"


class Message(models.Model):
    ROLE_CHOICES = (
        ('user', 'User'),
        ('assistant', 'Assistant'),
    )
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.role}: {self.content[:50]}"