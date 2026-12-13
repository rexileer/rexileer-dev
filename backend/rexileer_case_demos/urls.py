from django.urls import path, re_path

from . import priceflow, views
from .gate import NAMESPACE

app_name = NAMESPACE
urlpatterns = [
    path("meatbot/v1/<str:filename>", views.asset, name="asset"),
    path(
        "priceflow/v1/<str:filename>", priceflow.priceflow_asset, name="priceflow_asset"
    ),
    re_path(r"^(?P<remainder>.*)$", views.missing),
]
