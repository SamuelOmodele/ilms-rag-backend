from sentence_transformers import SentenceTransformer
from bot.models import LectureVectorEmbedding
import numpy as np
from nltk.tokenize import sent_tokenize
from textwrap import dedent
from decouple import config
from mistralai import Mistral
import uuid
import google.generativeai as genai



class LectureRAGEngine:
    def __init__(self, model_name="all-mpnet-base-v2", api_key=None, gemini_api_key=None):
        self.embedder = SentenceTransformer(model_name)
        self.api_key = api_key or config("MISTRAL_API_KEY")
        self.gemini_api_key = gemini_api_key or config("GEMINI_API_KEY")
        genai.configure(api_key=self.gemini_api_key)

    def embed(self, text: str) -> np.ndarray:
        return self.embedder.encode(text, normalize_embeddings=True)

    def search_embeddings(self, query: str, lecture_id: str = None, top_k: int = 10, threshold: float = 0.1):
        """Search embeddings for a query, optionally filtered by lecture_id."""
        sentences = sent_tokenize(query)
        query_vectors = [self.embed(s) for s in sentences]

        qs = LectureVectorEmbedding.objects.all()
        if lecture_id:
            # Convert string to UUID if necessary
            lecture_uuid = uuid.UUID(str(lecture_id))
            qs = qs.filter(lecture_note_id=lecture_uuid)

        results = []
        for obj in qs.distinct():
            chunk_vec = np.array(obj.embedding)
            max_sim = max(
                np.dot(q_vec, chunk_vec) / (np.linalg.norm(q_vec) * np.linalg.norm(chunk_vec))
                for q_vec in query_vectors
            )
            if max_sim >= threshold:
                results.append({
                    "similarity": max_sim,
                    "chunk": obj.chunk,
                    "model": obj.model_name,
                    "lecture_id": str(obj.lecture_note_id),
                })

        # Sort by similarity descending
        results.sort(key=lambda x: x["similarity"], reverse=True)
        return results[:top_k]

    def build_context(self, chunks: list[dict]):
        if not chunks:
            return ""
        return "\n".join([chunk["chunk"] for chunk in chunks])

    def build_prompt(self, context: str, question: str):
        if context:
            return dedent(f"""
                Use the following context to answer the question in plain text.
                - DO NOT use phrases like "Based on the provided context".
                - Avoid hedging statements like "does not explicitly state" for well-known facts.
                Context:
                {context}

                Question:
                {question}
            """)
        return dedent(f"""
            No relevant context found.

            Question:
            {question}
            Just give a brief response that result is not found in the documents.
        """)

    def ask_model(self, prompt: str):
        with Mistral(api_key=self.api_key) as client:
            res = client.chat.complete(
                model="mistral-small-latest",
                messages=[{"role": "user", "content": prompt}],
                stream=False
            )
        return res.choices[0].message.content
    
    def ask_gemini_with_context(self, context: str):
        # Combine context + question into a single prompt
        prompt = f"Here is the context:\n{context}"
        
        # Initialize Gemini model
        model = genai.GenerativeModel("gemini-2.5-flash")
        
        # Generate response
        response = model.generate_content(prompt)
        
        return response.text


    def run(self, question: str, lecture_id: str = None, top_k: int = 15):
        scored_chunks = self.search_embeddings(question, lecture_id=lecture_id, top_k=top_k)
        context = self.build_context(scored_chunks)
        prompt = self.build_prompt(context, question)
        answer = self.ask_gemini_with_context(prompt)

        return {
            "answer": answer,
            "chunks": scored_chunks
        }
