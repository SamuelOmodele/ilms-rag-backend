from django.core.management.base import BaseCommand, CommandError
import os
from bot.embedding_processor import EmbeddingProcessor  

class Command(BaseCommand):
    help = "Embed a file and save chunks to VectorEmbedding"

    def add_arguments(self, parser):
        parser.add_argument(
            "file_path",
            type=str,
            help="Path to the file to embed (PDF, DOCX, TXT)"
        )

    def handle(self, *args, **options):
        file_path = options["file_path"]

        if not os.path.exists(file_path):
            raise CommandError(f"File does not exist: {file_path}")

        processor = EmbeddingProcessor()
        processor.embed_file(file_path)

        self.stdout.write(self.style.SUCCESS(f"✅ Successfully embedded: {file_path}"))
