"""Course URLs."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r"", views.CourseViewSet, basename="course")

urlpatterns = [
    # Categories
    path("categories/", views.CategoryListView.as_view(), name="category-list"),
    # My enrollments / taught courses
    path("my/enrollments/", views.MyEnrollmentsView.as_view(), name="my-enrollments"),
    path("my/teaching/", views.MyTaughtCoursesView.as_view(), name="my-teaching"),
    # Sections
    path(
        "<slug:course_slug>/sections/",
        views.SectionListCreateView.as_view(),
        name="section-list-create",
    ),
    path(
        "<slug:course_slug>/sections/<int:pk>/",
        views.SectionDetailView.as_view(),
        name="section-detail",
    ),
    # Lessons
    path(
        "<slug:course_slug>/sections/<int:section_pk>/lessons/",
        views.LessonListCreateView.as_view(),
        name="lesson-list-create",
    ),
    path(
        "<slug:course_slug>/lessons/<slug:slug>/",
        views.LessonDetailView.as_view(),
        name="lesson-detail",
    ),
    # Reviews
    path(
        "<slug:course_slug>/reviews/",
        views.ReviewListCreateView.as_view(),
        name="review-list-create",
    ),
    # Router (CRUD)
    path("", include(router.urls)),
]
