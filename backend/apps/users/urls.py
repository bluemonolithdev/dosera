"""User profile URLs."""

from django.urls import path

from . import views

urlpatterns = [
    path("me/", views.MeView.as_view(), name="user-me"),
    path("me/password/", views.change_password, name="change-password"),
    path("me/instructor/", views.InstructorProfileView.as_view(), name="instructor-profile"),
    path("instructors/", views.InstructorListView.as_view(), name="instructor-list"),
    path("<int:id>/", views.UserDetailView.as_view(), name="user-detail"),
]
