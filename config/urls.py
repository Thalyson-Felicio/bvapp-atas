"""Rotas do projeto."""
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path("", RedirectView.as_view(url="/atas/")),
    path("", include("atas.urls")),
]
