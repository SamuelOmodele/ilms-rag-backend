from rest_framework import serializers
from bot.models import LectureNote

class ChabotSerializer(serializers.Serializer):
    question = serializers.CharField(required=True)
    lecture_id = serializers.UUIDField(required=False)


class LectureNoteUploadSerializer(serializers.Serializer):
    lecturer_id = serializers.IntegerField(required=True)
    file = serializers.FileField()
    

class LectureNoteSerializer(serializers.ModelSerializer):
    class Meta:

        model = LectureNote
        fields = [
            "id",
            "lecturer_id",
            "title",
            "media_type",
            "status",
            "file",
            "created_at",
        ]