"""Certificate URLs."""

from django.urls import path

from . import views

urlpatterns = [
    path("", views.MyCertificatesView.as_view(), name="my-certificates"),
    path("generate/<int:course_id>/", views.generate_certificate, name="generate-certificate"),
    path("verify/<uuid:certificate_number>/", views.verify_certificate, name="verify-certificate"),
]
