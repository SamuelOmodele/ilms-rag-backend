from django.core.management.base import BaseCommand, CommandError
from django.core.files import File
import os
from bot.models import LectureNote
from bot.lecture_embedding_processor import EmbeddingProcessor  

class Command(BaseCommand):
    help = "Embed a file and save chunks to VectorEmbedding"

    def add_arguments(self, parser):
        parser.add_argument(
            "file_path",
            type=str,
            help="Path to the file to embed (PDF, DOCX, TXT)"
        )
        parser.add_argument(
            "--title",
            type=str,
            default="hand_book",
            help="Title of the lecture note"
        )

    def handle(self, *args, **options):
        file_path = options["file_path"]
        title = options["title"]

        if not os.path.exists(file_path):
            raise CommandError(f"File does not exist: {file_path}")

        with open(file_path, "rb") as f:
            lecture_note = LectureNote.objects.create(
                lecturer_id=10,
                title=title,
                file=File(f, name=os.path.basename(file_path)),
                status="pending"
            )

        processor = EmbeddingProcessor()
        processor.process_lecture(lecture_note)

        self.stdout.write(self.style.SUCCESS(f"✅ Successfully embedded: {file_path}"))
