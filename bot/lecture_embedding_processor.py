import os
import mimetypes
import re
import uuid
import chardet
import nltk

from nltk.tokenize import sent_tokenize
from sentence_transformers import SentenceTransformer
from pypdf import PdfReader
from docx import Document
from pptx import Presentation

from bot.models import LectureNote, LectureVectorEmbedding



class EmbeddingProcessor:
    def __init__(self):
        self.model = SentenceTransformer("all-mpnet-base-v2")
        self.model_id = uuid.uuid4()
        self.model_name = "all-mpnet-base-v2"

    # ==========================================================
    # FILE EXTRACTION
    # ==========================================================
    def read_text_file(self, file_path):
        with open(file_path, "rb") as f:
            raw = f.read()
        encoding = chardet.detect(raw)["encoding"] or "utf-8"
        return raw.decode(encoding, errors="ignore")

    def pdf_to_text(self, file_path):
        reader = PdfReader(file_path)
        return "\n".join([(p.extract_text() or "") for p in reader.pages])

    def docx_to_text(self, file_path):
        doc = Document(file_path)
        return "\n".join([p.text for p in doc.paragraphs])

    def pptx_to_text(self, file_path):
        prs = Presentation(file_path)
        text = []
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text.append(shape.text)
        return "\n".join(text)

    def unsupported_media(self, file_path):
        """Fallback handler"""
        return ""

    def extract_text(self, file_path):
        mime, _ = mimetypes.guess_type(file_path)

        handlers = {
            "application/pdf": self.pdf_to_text,
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document": self.docx_to_text,
            "application/vnd.openxmlformats-officedocument.presentationml.presentation": self.pptx_to_text,
            "application/msword": self.docx_to_text,
            "application/vnd.ms-powerpoint": self.pptx_to_text,
        }

        handler = handlers.get(mime, self.read_text_file)
        return handler(file_path)

    # ==========================================================
    # MEDIA EXTENDED: AUDIO / VIDEO – placeholder
    # ==========================================================
    def extract_audio_text(self, file_path):
        """
        Hook this later to:
        - OpenAI Whisper
        - Deepgram
        - AssemblyAI
        """
        return ""

    def extract_video_text(self, file_path):
        """
        Hook this later to:
        - extract audio track
        - transcribe
        """
        return ""

    # ==========================================================
    # TEXT CLEANING
    # ==========================================================
    def clean_text(self, text):
        text = text.replace("-\n", "")
        text = re.sub(r"\n{3,}", "\n\n", text)
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"^\d+\s*$", "", text, flags=re.MULTILINE)
        return text.strip()

    # ==========================================================
    # SIMPLE CHUNKING
    # (you can swap your advanced chunking back if you prefer)
    # ==========================================================
    def chunk_text(self, text, chunk_size=300, overlap=50):
        sentences = sent_tokenize(text)
        chunks = []
        current = []

        for sentence in sentences:
            current.append(sentence)
            if len(" ".join(current).split()) >= chunk_size:
                chunks.append(" ".join(current))
                current = current[-overlap:]

        if current:
            chunks.append(" ".join(current))

        return chunks

    # ==========================================================
    # MAIN PROCESSOR
    # ==========================================================
    def process_lecture(self, lecture_note: LectureNote):
        file_path = lecture_note.file.path

        if not os.path.exists(file_path):
            lecture_note.status = "failed"
            lecture_note.save()
            return

        lecture_note.status = "processing"
        lecture_note.save()

        mime, _ = mimetypes.guess_type(file_path)

        # Choose correct extraction
        if mime and "audio" in mime:
            raw_text = self.extract_audio_text(file_path)
        elif mime and "video" in mime:
            raw_text = self.extract_video_text(file_path)
        else:
            raw_text = self.extract_text(file_path)

        text = self.clean_text(raw_text)

        if not text:
            lecture_note.status = "failed"
            lecture_note.failure_reason = "No extractable text"
            lecture_note.save()
            return

        chunks = self.chunk_text(text)

        embeddings = self.model.encode(
            chunks,
            normalize_embeddings=True,
            show_progress_bar=True
        )

        objs = [
            LectureVectorEmbedding(
                lecture_note=lecture_note,
                chunk=chunk,
                model_name=self.model_name,
                model_id=self.model_id,
                embedding=e.tolist(),
            )
            for chunk, e in zip(chunks, embeddings)
        ]

        LectureVectorEmbedding.objects.bulk_create(objs, batch_size=100)

        lecture_note.status = "completed"
        lecture_note.save()

        print(f"Completed embedding for {lecture_note.title}")
