"""Course views and viewsets."""

from django.db.models import Q
from rest_framework import generics, permissions, status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response

from utils.permissions import IsCourseOwner, IsEnrolled, IsInstructorOrAdmin

from .filters import CourseFilter
from .models import Category, Course, Enrollment, Lesson, Review, Section
from .serializers import (
    CategorySerializer,
    CourseDetailSerializer,
    CourseListSerializer,
    CourseWriteSerializer,
    EnrollmentSerializer,
    LessonSerializer,
    LessonWriteSerializer,
    ReviewSerializer,
    ReviewWriteSerializer,
    SectionSerializer,
    SectionWriteSerializer,
)


# ─── Categories ─────────────────────────────────────────────────────────


class CategoryListView(generics.ListAPIView):
    """List all active categories."""

    queryset = Category.objects.filter(is_active=True, parent=None)
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None  # Categories don't need pagination


# ─── Courses ────────────────────────────────────────────────────────────


class CourseViewSet(viewsets.ModelViewSet):
    """CRUD for courses with search, filter, and enrollment."""

    filterset_class = CourseFilter
    search_fields = ["title", "description", "short_description", "tags"]
    ordering_fields = ["created_at", "avg_rating", "total_students", "price", "total_duration_minutes"]
    ordering = ["-created_at"]

    def get_queryset(self):
        qs = Course.objects.select_related("instructor", "category")
        # Non-instructors/admins only see published
        if not self.request.user.is_authenticated or self.request.user.role == "student":
            return qs.filter(status="published")
        if self.request.user.role == "instructor":
            # Instructors see published + their own drafts
            return qs.filter(Q(status="published") | Q(instructor=self.request.user))
        return qs  # Admins see all

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return CourseWriteSerializer
        if self.action == "retrieve":
            return CourseDetailSerializer
        return CourseListSerializer

    def get_permissions(self):
        if self.action in ("create",):
            return [permissions.IsAuthenticated(), IsInstructorOrAdmin()]
        if self.action in ("update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated(), IsCourseOwner()]
        return [permissions.AllowAny()]

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def enroll(self, request, pk=None):
        """Enroll the current user in a course."""
        course = self.get_object()
        enrollment, created = Enrollment.objects.get_or_create(
            user=request.user,
            course=course,
            defaults={"payment_type": "free" if course.is_free else "subscription"},
        )
        if not created:
            if enrollment.is_active:
                return Response(
                    {"success": False, "message": "Already enrolled."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            enrollment.is_active = True
            enrollment.save()

        return Response(
            {"success": True, "message": "Enrolled successfully.", "enrollment": EnrollmentSerializer(enrollment).data},
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def unenroll(self, request, pk=None):
        """Unenroll from a course."""
        course = self.get_object()
        try:
            enrollment = Enrollment.objects.get(user=request.user, course=course)
            enrollment.is_active = False
            enrollment.save()
            return Response({"success": True, "message": "Unenrolled."})
        except Enrollment.DoesNotExist:
            return Response(
                {"success": False, "message": "Not enrolled."},
                status=status.HTTP_400_BAD_REQUEST,
            )

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def publish(self, request, pk=None):
        """Publish a draft course (instructor only)."""
        course = self.get_object()
        if course.instructor != request.user and request.user.role != "admin":
            return Response({"success": False, "message": "Not authorized."}, status=status.HTTP_403_FORBIDDEN)
        if course.lesson_count < 1:
            return Response(
                {"success": False, "message": "Course must have at least one lesson."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        course.status = "published"
        course.save(update_fields=["status"])
        return Response({"success": True, "message": "Course published."})


# ─── My Courses (Student) ──────────────────────────────────────────────


class MyEnrollmentsView(generics.ListAPIView):
    """List courses the current user is enrolled in."""

    serializer_class = EnrollmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Enrollment.objects.filter(user=self.request.user, is_active=True).select_related("course")


class MyTaughtCoursesView(generics.ListAPIView):
    """List courses the current instructor teaches."""

    serializer_class = CourseListSerializer
    permission_classes = [permissions.IsAuthenticated, IsInstructorOrAdmin]

    def get_queryset(self):
        return Course.objects.filter(instructor=self.request.user)


# ─── Sections ───────────────────────────────────────────────────────────


class SectionListCreateView(generics.ListCreateAPIView):
    """List/create sections for a course."""

    serializer_class = SectionWriteSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsInstructorOrAdmin()]

    def get_queryset(self):
        return Section.objects.filter(course__slug=self.kwargs["course_slug"])

    def get_serializer_class(self):
        if self.request.method == "GET":
            return SectionSerializer
        return SectionWriteSerializer

    def perform_create(self, serializer):
        course = Course.objects.get(slug=self.kwargs["course_slug"])
        serializer.save(course=course)


class SectionDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Get/update/delete a section."""

    serializer_class = SectionWriteSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsInstructorOrAdmin()]

    def get_queryset(self):
        return Section.objects.filter(course__slug=self.kwargs["course_slug"])


# ─── Lessons ────────────────────────────────────────────────────────────


class LessonListCreateView(generics.ListCreateAPIView):
    """List/create lessons within a section."""

    def get_permissions(self):
        if self.request.method == "GET":
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsInstructorOrAdmin()]

    def get_serializer_class(self):
        if self.request.method == "GET":
            return LessonSerializer
        return LessonWriteSerializer

    def get_queryset(self):
        return Lesson.objects.filter(
            section__course__slug=self.kwargs["course_slug"],
            section__id=self.kwargs["section_pk"],
        )


class LessonDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Get/update/delete a lesson."""

    lookup_field = "slug"

    def get_permissions(self):
        if self.request.method == "GET":
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsInstructorOrAdmin()]

    def get_serializer_class(self):
        if self.request.method == "GET":
            return LessonSerializer
        return LessonWriteSerializer

    def get_queryset(self):
        return Lesson.objects.filter(section__course__slug=self.kwargs["course_slug"])


# ─── Reviews ────────────────────────────────────────────────────────────


class ReviewListCreateView(generics.ListCreateAPIView):
    """List/create reviews for a course."""

    ordering_fields = ["created_at", "rating", "helpful_count"]
    ordering = ["-helpful_count", "-created_at"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def get_serializer_class(self):
        if self.request.method == "GET":
            return ReviewSerializer
        return ReviewWriteSerializer

    def get_queryset(self):
        return Review.objects.filter(course__slug=self.kwargs["course_slug"])

    def perform_create(self, serializer):
        course = Course.objects.get(slug=self.kwargs["course_slug"])
        serializer.save(user=self.request.user, course=course)
