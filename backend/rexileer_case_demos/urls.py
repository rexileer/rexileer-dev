from django.urls import path, re_path

from . import views
from .gate import NAMESPACE

app_name = NAMESPACE
urlpatterns = [
    path("meatbot/v1/<str:filename>", views.asset, name="asset"),
    re_path(r"^(?P<remainder>.*)$", views.missing),
]
