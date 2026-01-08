from bot.api.views import ChabotView, EmbedLectureNoteView, LectureChabotView, LecturerNotesView, LecturerNoteView, MedicalChabotView
from django.urls import path


urlpatterns = [
    path("chatbot/", ChabotView.as_view(), name="chatbot"),
    path("embed-lecture-note/", EmbedLectureNoteView.as_view(), name="embed_lecture"),
    path("lecture-chatbot/", LectureChabotView.as_view(), name="lecture_chatbot"),
    path("lecturer-notes/<int:lecturer_id>/", LecturerNotesView.as_view(), name="lecturer_notes"),
    path("lecturer-note/<uuid:note_id>/", LecturerNoteView.as_view(), name="lecturer_note"),
    path("medical-chatbot/", MedicalChabotView.as_view(), name="medical_chatbot")
]