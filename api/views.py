from rest_framework.views import APIView
from rest_framework.response import Response


class SayHelloVew(APIView):
    def get(self, request, *args, **kwargs):
        return Response({"message": "Hello Boss."})
