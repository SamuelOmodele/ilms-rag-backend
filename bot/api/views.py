from django.shortcuts import render
# Create your views here.

from drf_spectacular.utils import extend_schema, OpenApiExample
from rest_framework.generics import GenericAPIView, ListAPIView, RetrieveAPIView
from bot.api.serializers import ChabotSerializer, LectureNoteUploadSerializer, LectureNoteSerializer
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status
from bot.models import LectureNote, Conversation, Message
from bot.rag_engine import RAGEngine
from rest_framework.parsers import MultiPartParser
import tempfile
import os
from rest_framework.views import APIView

from bot.lecture_embedding_processor import EmbeddingProcessor
from bot.lecture_rag_engine import LectureRAGEngine
from medicals.rag_service.rag_engine import RAGEngine as MedicalRagEngine


class EmbedLectureNoteView(GenericAPIView):
    permission_classes = [AllowAny,]
    parser_classes = [MultiPartParser]
    serializer_class = LectureNoteUploadSerializer
    
    @extend_schema(
        examples=[
            OpenApiExample(
                "Success Example",
                response_only=True,
                value={
                    "message": "Lecture note embedded successfully",
                    "lecture_id": 123,
                    "model_id": "abc123xyz",
                    "model_name": "OpenAI-Embedding-Model",
                },
            ),
            OpenApiExample(
                "No File Uploaded Example",
                response_only=True,
                value={
                    "message": "No file uploaded"
                },
            ),
            OpenApiExample(
                "Embedding Failed Example",
                response_only=True,
                value={
                    "message": "Failed to embed file",
                    "error": "Detailed error message"
                },
            ),
        ]
    )
    def post(self, request):
        uploaded_file = request.FILES.get("file")
        lecturer_id = request.data.get("lecturer_id")

        if not uploaded_file:
            return Response({"message": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)

        # Create a LectureNote instance
        lecture_note = LectureNote.objects.create(
            lecturer_id=lecturer_id,
            title=uploaded_file.name,
            file=uploaded_file,
            status="pending"
        )

        processor = EmbeddingProcessor()

        try:
            processor.process_lecture(lecture_note)
        except Exception as e:
            lecture_note.status = "failed"
            lecture_note.save()
            return Response(
                {"message": "Failed to embed file", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        return Response(
            {
                "message": "Lecture note embedded successfully",
                "lecture_id": lecture_note.id,
                "model_id": str(processor.model_id),
                "model_name": processor.model_name,
            },
            status=status.HTTP_201_CREATED
        )

    

class LectureChabotView(GenericAPIView):
    serializer_class = ChabotSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        question = serializer.validated_data.get("question")
        lecture_id = serializer.validated_data.get("lecture_id") 

        engine = LectureRAGEngine()
        response = engine.run(question=question, lecture_id=lecture_id)

        return Response(
            {
                "question": question,
                "answer": response["answer"],
                # "chunks": response["chunks"],  # includes text, similarity, lecture_id
            },
            status=status.HTTP_200_OK
        )
        
        
class LecturerNotesView(ListAPIView):
    permission_classes = [AllowAny,]
    serializer_class = LectureNoteSerializer
    
    def get_queryset(self):
        lecturer_id = self.kwargs.get("lecturer_id")
        return LectureNote.objects.filter(lecturer_id=lecturer_id).order_by("-created_at")

class LecturerNoteView(RetrieveAPIView):
    permission_classes = [AllowAny,]
    serializer_class = LectureNoteSerializer

    def get_object(self):
        note_id = self.kwargs.get("note_id")
        return LectureNote.objects.filter(id=note_id).first()
    
# SAMUEL ENEMAKWU AMEH
class ChabotView(GenericAPIView):
    serializer_class = ChabotSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        question = serializer.validated_data["question"]

        engine = RAGEngine()
        answer = engine.run(question)

        return Response(
            {
                "question": question,
                "answer": answer
            },
            status=status.HTTP_200_OK
        )



class MedicalChabotView(GenericAPIView):
    serializer_class = ChabotSerializer
    permission_classes = [IsAuthenticated,]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        question = serializer.validated_data["question"]
        user = self.request.user

        # Get or create conversation (simple logic: get last one)
        conversation = Conversation.objects.filter(user=user).last()
        if not conversation:
            conversation = Conversation.objects.create(user=user)

        # Save user message
        Message.objects.create(conversation=conversation, role='user', content=question)

        # Get history (last 10 messages, excluding the one we just saved to avoid duplication in prompt if engine doesn't handle it, 
        # but usually we want previous context. The engine adds the current question separately.)
        # Actually engine takes history list.
        # We'll fetch the last 10 messages *before* the current one.
        previous_messages = conversation.messages.order_by('created_at').exclude(content=question).values('role', 'content')[:10]
        # Wait, exclude might match others. Better slice.
        
        # Better: get all messages, use last 10 excluding the very last one we just added?
        # Or just pass the history as is, and let the engine decide. The engine splits context and current question.
        # So we should pass messages BEFORE the current question.
        
        msgs = list(conversation.messages.order_by('created_at').values('role', 'content'))
        # The last one is the current question.
        history = msgs[:-1][-10:] # Last 10 messages excluding current
        
        engine = MedicalRagEngine(user=user)
        answer = engine.run(question, conversation_history=history)

        # Save assistant message
        Message.objects.create(conversation=conversation, role='assistant', content=answer)

        return Response(
            {
                "question": question,
                "answer": answer
            },
            status=status.HTTP_200_OK
        )


# def test_rag_engine_run():
#     engine = RAGEngine()
#     question = "Can I know the doctors with appointments?, list there names and emails".lower()
#     answer = engine.run(question)
#     print("Answer:", answer)