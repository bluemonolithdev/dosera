"""Custom permission classes for Dosera."""

from rest_framework.permissions import BasePermission


class IsStudent(BasePermission):
    """Allow access only to students."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "student"


class IsInstructor(BasePermission):
    """Allow access only to instructors."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "instructor"


class IsAdmin(BasePermission):
    """Allow access only to admins."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "admin"


class IsInstructorOrAdmin(BasePermission):
    """Allow access to instructors or admins."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ("instructor", "admin")


class IsCourseOwner(BasePermission):
    """Allow access only to the course instructor."""

    def has_object_permission(self, request, view, obj):
        return obj.instructor == request.user


class IsEnrolled(BasePermission):
    """Allow access only if user is enrolled in the course."""

    def has_object_permission(self, request, view, obj):
        from apps.courses.models import Enrollment

        course = getattr(obj, "course", obj)
        if hasattr(course, "section"):
            course = course.section.course
        return Enrollment.objects.filter(user=request.user, course=course, is_active=True).exists()


class IsOwnerOrReadOnly(BasePermission):
    """Object-level: owner can edit, others read-only."""

    def has_object_permission(self, request, view, obj):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        return obj.user == request.user
