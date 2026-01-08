from typing import List
import uuid
from sentence_transformers import SentenceTransformer


class EmbeddingService:
    def __init__(self, model_name: str = "BAAI/bge-base-en-v1.5"):
        self.model_name = model_name
        self.model = SentenceTransformer(model_name)
        self.model_id = uuid.uuid4()

    def get_embedding(self, text: str) -> List[float]:
        """
        Returns a single vector for a single text.
        """
        text = text.replace("\n", " ").strip()
        embedding = self.model.encode(text, normalize_embeddings=True)
        return embedding.tolist()

    def get_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Returns vectors for a batch of texts.
        Much faster and more memory friendly.
        """
        texts = [t.replace("\n", " ").strip() for t in texts]
        embeddings = self.model.encode(
            texts,
            normalize_embeddings=True,
            batch_size=32,
            show_progress_bar=True
        )
        return [e.tolist() for e in embeddings]
