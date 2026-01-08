import os
import django

# Setup Django environment
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mysite.settings")
django.setup()

from medicals.models import Consultation, Vitals, Drug, Prescription, LabTestRequest, LabOrder
from medicals.embedding_service.embedding import EmbeddingService
from medicals.embedding_service.manager import EmbeddingManager

def embed_data():
    print("Initializing embedding service...")
    embedding_service = EmbeddingService()
    manager = EmbeddingManager(embedding_service)

    models_to_embed = [
        (Consultation, "Consultation"),
        (Vitals, "Vitals"),
        (Drug, "Drug"),
        (Prescription, "Prescription"),
        (LabTestRequest, "LabTestRequest"),
        (LabOrder, "LabOrder")
    ]

    for ModelClass, model_name in models_to_embed:
        print(f"\nProcessing {model_name}...")
        objects = ModelClass.objects.all()
        count = objects.count()
        print(f"Found {count} {model_name} records.")

        if count == 0:
            continue

        print(f"Generating embeddings for {model_name}...")
        for i, obj in enumerate(objects):
            try:
                manager.generate_or_update_embedding(obj)
                print(f"[{i+1}/{count}] Generated embedding for {model_name} ID: {obj.id}")
            except Exception as e:
                print(f"[{i+1}/{count}] Failed for {model_name} ID: {obj.id}. Error: {e}")

    print("\nEmbeddings generation completed for all selected models.")

if __name__ == "__main__":
    embed_data()
