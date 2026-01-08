from sentence_transformers import SentenceTransformer
from bot.models import VectorEmbedding
import numpy as np
from nltk.tokenize import sent_tokenize
from textwrap import dedent
from decouple import config
from mistralai import Mistral


class RAGEngine:
    def __init__(self, model_name="all-mpnet-base-v2", api_key=None):
        self.embedder = SentenceTransformer(model_name)
        self.api_key = api_key or config("MISTRAL_API_KEY")

    def embed(self, text: str) -> np.ndarray:
        return self.embedder.encode(text)

    def search_embeddings(self, query: str, top_k: int = 30):
        sentences = sent_tokenize(query)
        query_vectors = [self.embed(s) for s in sentences]

        keywords = [w.lower() for w in query.split()]

        qs = VectorEmbedding.objects.none()
        for kw in keywords:
            qs |= VectorEmbedding.objects.filter(chunk__icontains=kw)

        results = []
        for obj in qs.distinct():
            chunk_vec = np.array(obj.embedding)
            max_sim = max(
                np.dot(q_vec, chunk_vec) / (np.linalg.norm(q_vec) * np.linalg.norm(chunk_vec))
                for q_vec in query_vectors
            )
            results.append((max_sim, obj.chunk))

        results.sort(reverse=True)
        return results[:top_k]

    def filter_chunks(self, scored_chunks, threshold: float = 0.1):
        return [chunk for score, chunk in scored_chunks if score >= threshold]

    def build_context(self, chunks: list[str]):
        if not chunks:
            return ""
        return "\n".join(chunks)

    def build_prompt(self, context: str, question: str):
        if context:
            return dedent(
                f"""
                Use the following context to answer the question in plain text.

                Context:
                {context}

                Question:
                {question}
                """
            )
        return dedent(
            f"""
            No relevant context found.

            Question:
            {question}
            Just give a brief response that result is not found in the documents.
            """
        )

    def ask_model(self, prompt: str):
        with Mistral(api_key=self.api_key) as client:
            res = client.chat.complete(
                model="mistral-small-latest",
                messages=[{"role": "user", "content": prompt}],
                stream=False
            )
        return res.choices[0].message.content

    def run(self, question: str, top_k: int = 15):
        scored = self.search_embeddings(question, top_k=top_k)
        filtered = self.filter_chunks(scored)
        context = self.build_context(filtered)
        prompt = self.build_prompt(context, question)
        return self.ask_model(prompt)


# # Example usage
# if __name__ == "__main__":
#     engine = RAGEngine()
#     answer = engine.run("What is health")
#     print("Answer:", answer)


# bot/utils/retrieval.py
# from bot.models import VectorEmbedding
# from sentence_transformers import SentenceTransformer
# from django.db.models import F
# from pgvector.django import CosineDistance

# class RAGRetriever:
#     def __init__(self, model_name="all-mpnet-base-v2"):
#         self.model = SentenceTransformer(model_name)
    
#     def retrieve(self, query, top_k=5, model_id=None, score_threshold=0.3):
#         """
#         Retrieve most relevant chunks for a query
        
#         Args:
#             query: User's question
#             top_k: Number of chunks to return
#             model_id: Filter by specific embedding model (optional)
#             score_threshold: Minimum similarity score (0-1)
#         """
#         # Encode query
#         query_embedding = self.model.encode(query, normalize_embeddings=True)
        
#         # Query database with IVFFlat index
#         queryset = VectorEmbedding.objects.annotate(
#             distance=CosineDistance('embedding', query_embedding)
#         )
        
#         # Optional: filter by model_id
#         if model_id:
#             queryset = queryset.filter(model_id=model_id)
        
#         # Get top results
#         results = queryset.order_by('distance')[:top_k]
        
#         # Filter by threshold and format
#         context_chunks = []
#         for result in results:
#             similarity = 1 - result.distance  # Convert distance to similarity
            
#             if similarity >= score_threshold:
#                 context_chunks.append({
#                     'text': result.chunk,
#                     'similarity': similarity,
#                     'model': result.model_name,
#                     'created': result.created_at
#                 })
        
#         return context_chunks
    
#     def format_context(self, chunks):
#         """Format retrieved chunks for LLM context"""
#         if not chunks:
#             return "No relevant information found."
        
#         context_parts = []
#         for i, chunk in enumerate(chunks, 1):
#             context_parts.append(
#                 f"[Source {i}] (Relevance: {chunk['similarity']:.2%})\n{chunk['text']}"
#             )
        
#         return "\n\n---\n\n".join(context_parts)


# # ============ USAGE ============
# retriever = RAGRetriever()

# query = "What is the course unit of CSC583?"
# chunks = retriever.retrieve(query, top_k=3)
# context = retriever.format_context(chunks)

# print(context)
