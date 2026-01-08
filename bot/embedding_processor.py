import os
import mimetypes
import re
import chardet
from nltk.tokenize import sent_tokenize
from sentence_transformers import SentenceTransformer
from bot.models import VectorEmbedding
from pypdf import PdfReader
from docx import Document
import nltk
import uuid

# nltk.download("punkt")
# nltk.download("punkt_tab")

class EmbeddingProcessor:
    def __init__(self):
        self.model = SentenceTransformer("all-mpnet-base-v2")
        self.model_id = uuid.uuid4()
        self.model_name = "all-mpnet-base-v2"

    # ============ FILE EXTRACTION (Your Original) ============
    def read_text_file(self, file_path):
        with open(file_path, "rb") as f:
            raw = f.read()
        encoding = chardet.detect(raw)["encoding"] or "utf-8"
        return raw.decode(encoding, errors="ignore")

    def pdf_to_text(self, file_path):
        reader = PdfReader(file_path)
        return "\n".join([page.extract_text() or "" for page in reader.pages])

    def docx_to_text(self, file_path):
        doc = Document(file_path)
        return "\n".join(p.text for p in doc.paragraphs)

    def extract_text(self, file_path):
        mime, _ = mimetypes.guess_type(file_path)
        handlers = {
            "application/pdf": self.pdf_to_text,
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document": self.docx_to_text,
        }
        handler = handlers.get(mime, self.read_text_file)
        return handler(file_path)

    # ============ IMPROVED TEXT CLEANING ============
    def clean_text(self, text):
        """Better cleaning that preserves structure"""
        # Fix hyphenation
        text = text.replace("-\n", "")
        
        # Preserve paragraph breaks (don't collapse all newlines)
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # Normalize spaces but keep single newlines for structure
        text = re.sub(r'[ \t]+', ' ', text)
        
        # Remove standalone page numbers
        text = re.sub(r'^\d+\s*$', '', text, flags=re.MULTILINE)
        
        return text.strip()

    # ============ SPECIALIZED EXTRACTION FOR HANDBOOKS ============
    def extract_course_entries(self, text):
        """
        Extract individual course entries like:
        CSC 583 COMPUTER AND INFORMATION SECURITY
        (course description...)
        Semester 2, LH 30; PH 45; 3U; Status R
        """
        courses = []
        
        # Pattern to find course codes
        pattern = r'(CSC\s*\d{3}\s+[A-Z\s&,\-()]+?)(?=Semester|\nCSC\s*\d{3}|$)'
        
        lines = text.split('\n')
        i = 0
        
        while i < len(lines):
            line = lines[i].strip()
            
            # Check if line starts with CSC XXX
            if re.match(r'^CSC\s*\d{3}', line):
                course_block = [line]
                i += 1
                
                # Collect next 5-15 lines (course description)
                line_count = 0
                while i < len(lines) and line_count < 15:
                    next_line = lines[i].strip()
                    
                    # Stop if we hit another course code
                    if re.match(r'^CSC\s*\d{3}', next_line):
                        break
                    
                    if next_line:
                        course_block.append(next_line)
                        
                        # Stop if we hit the semester/units line
                        if re.search(r'Semester|LH.*PH.*Status', next_line):
                            break
                    
                    i += 1
                    line_count += 1
                
                # Combine into single entry
                course_text = ' '.join(course_block)
                
                # Only add if it has substantial content
                if len(course_text.split()) > 10:
                    courses.append(course_text)
            else:
                i += 1
        
        return courses

    def extract_course_tables(self, text):
        """
        Extract course listing tables with columns:
        Course Title | LH/T | PH | Units | Status | Semester
        """
        tables = []
        lines = text.split('\n')
        
        table_buffer = []
        in_table = False
        
        for line in lines:
            # Detect table headers or rows
            has_units = re.search(r'\d+\s+(C|R|E)\s+[12]', line)
            has_columns = re.search(r'(LH|PH|Units|Status|Semester)', line)
            
            if has_units or has_columns:
                in_table = True
                table_buffer.append(line.strip())
            elif in_table:
                if line.strip():
                    table_buffer.append(line.strip())
                else:
                    # End of table - save it
                    if len(table_buffer) > 3:
                        tables.append('\n'.join(table_buffer))
                    table_buffer = []
                    in_table = False
        
        if table_buffer and len(table_buffer) > 3:
            tables.append('\n'.join(table_buffer))
        
        return tables

    def detect_section_header(self, line):
        """Detect if a line is a section header"""
        line = line.strip()
        
        if not line or len(line) < 3:
            return False
        
        # Check various header patterns
        is_all_caps = line.isupper() and len(line.split()) < 12
        is_title_case = re.match(r'^[A-Z][a-z\s]{5,60}$', line)
        is_numbered = re.match(r'^\d+\.?\s+[A-Z]', line)
        is_short_caps = line.isupper() and len(line) < 80
        
        return is_all_caps or is_title_case or is_numbered or is_short_caps

    # ============ ENHANCED CHUNKING ============
    def chunk_text(self, text, chunk_size=300, overlap=50):
        """
        Multi-strategy chunking:
        1. Extract course entries first (highest priority)
        2. Extract tables
        3. Chunk remaining text by sections
        4. Apply smart overlap
        """
        all_chunks = []
        
        # Strategy 1: Extract individual course entries
        course_entries = self.extract_course_entries(text)
        for course in course_entries:
            if len(course.split()) >= 20:  # Minimum size
                all_chunks.append({
                    'text': course,
                    'type': 'course_entry'
                })
        
        # Strategy 2: Extract course tables
        tables = self.extract_course_tables(text)
        for table in tables:
            if len(table.split()) >= 30:
                all_chunks.append({
                    'text': table,
                    'type': 'table'
                })
        
        # Strategy 3: Remove extracted content and chunk the rest
        remaining_text = text
        for chunk in all_chunks:
            remaining_text = remaining_text.replace(chunk['text'], '')
        
        # Now chunk remaining text with section awareness
        section_chunks = self._chunk_by_sections(remaining_text, chunk_size, overlap)
        all_chunks.extend(section_chunks)
        
        # Return just the text (for compatibility with your original code)
        return [chunk['text'] for chunk in all_chunks]

    def _chunk_by_sections(self, text, chunk_size=300, overlap=50):
        """Chunk text while preserving section structure"""
        lines = text.split('\n')
        chunks = []
        
        current_section = ""
        current_chunk = []
        current_words = 0
        
        for line in lines:
            line = line.strip()
            
            if not line:
                continue
            
            # Check if this is a section header
            if self.detect_section_header(line) and not re.match(r'^CSC\s+\d', line):
                # Save previous chunk if exists
                if current_chunk and current_words >= 50:
                    chunk_text = ' '.join(current_chunk)
                    chunks.append({
                        'text': chunk_text,
                        'type': 'section'
                    })
                
                # Start new section
                current_section = line
                current_chunk = [current_section]
                current_words = len(line.split())
            else:
                # Add line to current chunk
                line_words = len(line.split())
                
                # If chunk is getting too large, split it
                if current_words + line_words > chunk_size and current_chunk:
                    # Save current chunk
                    chunk_text = ' '.join(current_chunk)
                    if current_words >= 50:
                        chunks.append({
                            'text': chunk_text,
                            'type': 'section'
                        })
                    
                    # Start new chunk with overlap
                    overlap_text = ' '.join(current_chunk[-3:])  # Last 3 sentences
                    if current_section:
                        current_chunk = [current_section, overlap_text, line]
                    else:
                        current_chunk = [overlap_text, line]
                    
                    current_words = len(' '.join(current_chunk).split())
                else:
                    current_chunk.append(line)
                    current_words += line_words
        
        # Don't forget last chunk
        if current_chunk and current_words >= 50:
            chunks.append({
                'text': ' '.join(current_chunk),
                'type': 'section'
            })
        
        return chunks

    # ============ MAIN EMBEDDING (Enhanced) ============
    def embed_file(self, file_path, batch_size=32):
        if not os.path.exists(file_path):
            print(f"❌ File not found: {file_path}")
            return

        print(f"📄 Extracting text from: {file_path}")
        raw_text = self.extract_text(file_path)
        text = self.clean_text(raw_text)

        if not text:
            print("⚠️ No text extracted after cleaning. Skipping file.")
            return

        print(f"📊 Extracted {len(text.split()):,} words")
        
        # Enhanced chunking
        print(f"✂️  Chunking with multiple strategies...")
        chunks = self.chunk_text(text)
        
        if not chunks:
            print("⚠️ No chunks created. Skipping file.")
            return
        
        print(f"📦 Created {len(chunks)} chunks")
        
        # Batch encode for efficiency
        print(f"🧠 Encoding chunks...")
        all_embeddings = []
        
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            batch_embeddings = self.model.encode(
                batch,
                show_progress_bar=True,
                normalize_embeddings=True  # Better for cosine similarity
            )
            all_embeddings.extend(batch_embeddings)
        
        # Create objects with your model structure
        objs = [
            VectorEmbedding(
                chunk=chunk,
                model_name=self.model_name,
                model_id=self.model_id,
                embedding=embedding.tolist()
            )
            for chunk, embedding in zip(chunks, all_embeddings)
        ]
        
        # Bulk create
        print(f"💾 Saving to database...")
        VectorEmbedding.objects.bulk_create(objs, batch_size=100)
        
        print(f"✅ Done! Saved {len(chunks)} chunks from {file_path}")
        print(f"📈 Average chunk size: {sum(len(c.split()) for c in chunks) / len(chunks):.0f} words")
        print(f"🔑 Model ID: {self.model_id}")

    # ============ UTILITY: Clear Embeddings ============
    def clear_embeddings(self, model_id=None):
        """Clear old embeddings before re-processing"""
        if model_id:
            count = VectorEmbedding.objects.filter(model_id=model_id).delete()[0]
            print(f"🗑️  Deleted {count} embeddings for model {model_id}")
        else:
            count = VectorEmbedding.objects.all().delete()[0]
            print(f"🗑️  Deleted all {count} embeddings")