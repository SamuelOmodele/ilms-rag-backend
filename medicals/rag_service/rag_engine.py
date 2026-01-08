from sentence_transformers import SentenceTransformer
from bot.models import MedicalVectorEmbedding
import numpy as np
from nltk.tokenize import sent_tokenize
from textwrap import dedent
from decouple import config
from mistralai import Mistral
import openai 
import google.generativeai as genai
from django.db.models import Count, Q
from accounts.models import User

openai.api_key = config("GEMINI_API_KEY")


class RAGEngine:
    def __init__(self, model_name="BAAI/bge-base-en-v1.5", user=None, api_key=None, gemini_api_key=None):
        self.embedder = SentenceTransformer(model_name)
        self.api_key = api_key or config("MISTRAL_API_KEY")
        self.gemini_api_key = gemini_api_key or config("GEMINI_API_KEY")
        self.user=user
        genai.configure(api_key=self.gemini_api_key)

    def embed(self, text: str) -> np.ndarray:
        return self.embedder.encode(text, normalize_embeddings=True)
    

    def user_to_text(self, user):
        
        if not user:
            return "No user information provided."
        
        parts = [
            f"User ID: {user.id}",
            f"Username: {getattr(user, 'username', '')}",
            f"Name: {user.get_full_name() if hasattr(user, 'get_full_name') else ''}",
            f"Email: {getattr(user, 'email', '')}",
            f"Role: {getattr(user, 'role', '')}",
            f"Active: {'Yes' if getattr(user, 'is_active', False) else 'No'}",
        ]
        return " | ".join(filter(None, parts))

    def search_embeddings(self, query: str, top_k: int = 1000, min_sim: float = 0.5):
        """
        Retrieve the most relevant chunks based on vector similarity.
        Only chunks with cosine similarity above `min_sim` are returned.
        """
        # Encode the full query as a single vector and normalize
        query_vec = np.array(self.embed(query), dtype=np.float32)
        query_norm = np.linalg.norm(query_vec)
        if query_norm == 0:
            return []
        query_vec /= query_norm

        # Retrieve all embeddings from DB
        qs = MedicalVectorEmbedding.objects.all()
        
        results = []
        obj_count = 0
        for obj in qs:
            chunk_vec = np.array(obj.embedding, dtype=np.float32)
            norm_chunk = np.linalg.norm(chunk_vec)
            if norm_chunk == 0:
                continue  # skip invalid embeddings

            # Normalize chunk vector
            chunk_vec /= norm_chunk

            # Compute cosine similarity
            sim = np.dot(query_vec, chunk_vec)
            obj_count += 1
            if sim >= min_sim:
                results.append((sim, obj.chunk))
        print(obj_count, "embeddings compared.")

        # Sort by similarity descending
        results.sort(key=lambda x: x[0], reverse=True)
        
        return results[:top_k]


    def search_embeddings(self, query: str, top_k: int = 100, min_sim: float = 0.0):
        from pgvector.django import CosineDistance
        """
        Use pgvector's index for efficient similarity search
        """
        query_vector = self.embed(query)
        
        results = MedicalVectorEmbedding.objects.annotate(
            similarity=1 - CosineDistance('embedding', query_vector)
        ).filter(
            similarity__gte=min_sim
        ).order_by('-similarity')[:top_k]
        print([(r.similarity, r.chunk) for r in results], "EMBEDING FOUND")
        return [(r.similarity, r.chunk) for r in results]


    def filter_chunks(self, scored_chunks, threshold: float = None):
        return [chunk for _, chunk in scored_chunks]  # ignore threshold entirely

    def filter_chunks(self, scored_chunks, threshold: float = 0.5):
        """
        Returns only chunks that meet a minimum similarity score.
        """
        if threshold is None:
            return [chunk for _, chunk in scored_chunks]
            
        return [chunk for score, chunk in scored_chunks if score >= threshold]
    
    def build_context(self, chunks: list[str]):
        if not chunks:
            return ""
        return "\n".join(chunks)
    

    def build_user_system_summary(self):
        # ---------------- STAFF ----------------
        staff_qs = User.objects.exclude(role__iexact="patient")

        total_staff = staff_qs.count()
        active_staff = staff_qs.filter(is_active=True).count()

        # Count staff by role
        staff_role_counts = (
            staff_qs
            .values("role")
            .annotate(
                total=Count("id"),
                active=Count("id", filter=Q(is_active=True))
            )
        )

        staff_roles = {}
        for item in staff_role_counts:
            role = item["role"]
            staff_roles[role] = {
                "total": item["total"],
                "active": item["active"]
            }

        # ---------------- PATIENTS ----------------
        patient_qs = User.objects.filter(role__iexact="patient")

        total_patients = patient_qs.count()
        active_patients = patient_qs.filter(is_active=True).count()

        # ---------------- FINAL JSON ----------------
        summary = {
            "type": "user_system_summary",
            "staff": {
                "total": total_staff,
                "active": active_staff,
                "by_role": staff_roles
            },
            "patients": {
                "total": total_patients,
                "active": active_patients
            }
        }

        return summary

        
    def build_prompt(self, context: str, question: str, conversation_history: list = None):
        """
        You are given the following context containing user or appointment records.
        Answer the question as precisely as possible. 
        Only include the exact information requested; do not add extra commentary or summaries., be acccurate as possible behave like one with advanced knowledge
        Present the answer in a clear, human-readable format, response intelligently not a response to computer or machine 
        When questions related to patients are asked, try add PATIENT ID
        """
        user_text = self.user_to_text(self.user)

        history_str = ""
        if conversation_history:
            history_str = "\nPrevious Conversation:\n"
            for msg in conversation_history:
                history_str += f"{msg['role'].capitalize()}: {msg['content']}\n"

        
        if context:
            return dedent(
                f"""
                You are an intelligent clinical assistant integrated into an Electronic Health Record (EHR) system.

                STRICT RULES:
                - Answer ONLY using the information explicitly available in the context or database summary.
                - DO NOT guess, infer, or assume missing information.
                - If a consultation, appointment, or relationship is not found, clearly state:
                "No consultation record found for the specified patient and doctor."
                - DO NOT use phrases like "Based on the provided context".
                - Use a professional, human, clinical tone (not academic, not machine-like).
                - When referring to patients, ALWAYS prioritize name, followed by PATIENT ID.
                - When mentioning multiple users, ALWAYS state their roles explicitly 
                    (e.g., "patient", "Dr", "Pharmacist").
                    If one user has role=Doctor, refer to them as "Dr. <Name>".
                - Apply basic clinical knowledge when interpreting medical history.
                - Conditions such as asthma, diabetes, and hypertension are chronic by default.
                - Do NOT add uncertainty where none exists.
                - DO NOT use phrases like "Based on the provided context".
                - Avoid hedging statements like "does not explicitly state" for well-known facts.
                
                Requesting User:
                {user_text}
                
                Context:
                {context}

                {history_str}

                Question:
                {question}

                Answer:
                """
            )

        return dedent(
            f"""
            There is no relevant context available to answer the question.

            {history_str}

            Question:
            {question}

            Answer:
            Indicate clearly that the information cannot be found in the provided documents.
            """
        )


    def ask_model(self, prompt: str):
        with Mistral(api_key=self.api_key) as client:
            res = client.chat.complete(
                model="mistral-small-latest",
                messages=[{"role": "user", "content": prompt}],
                stream=False,
                temperature=0
            )
        return res.choices[0].message.content
    
    def ask_gemini(self, prompt: str):
        openai.api_key = self.gemini_api_key
        res = openai.chat.completions.create(
            model="gemini-2.5-flash",  # adjust to your Gemini model
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )
        return res.choices[0].message.content
    
    def ask_gemini_with_context(self, context: str):
        
        # Combine context + question into a single prompt
        prompt = f"Here is the context:\n{context}"
        
        # Initialize Gemini model
        model = genai.GenerativeModel("gemini-2.5-flash")
        
        # Generate response
        response = model.generate_content(prompt, generation_config=genai.types.GenerationConfig(temperature=0.05))
        
        return response.text


    def run(self, question: str, top_k: int = 1000, conversation_history: list = None):
        scored = self.search_embeddings(question, top_k=top_k)
        filtered = self.filter_chunks(scored)
        # print(len(filtered), "FILTERED_CONTEXT")
        context = self.build_context(filtered)
        prompt = self.build_prompt(context, question, conversation_history)
        return self.ask_gemini_with_context(prompt)

