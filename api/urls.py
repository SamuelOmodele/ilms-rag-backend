from django.urls import path
from api.views import SayHelloVew

app_name = "api"

urlpatterns = [path("say-hello/", SayHelloVew.as_view(), name="say_hello")]
