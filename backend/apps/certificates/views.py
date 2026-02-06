"""Certificate views."""

import logging

from django.db.models import Avg
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from apps.interactive.models import UserResponse
from apps.progress.models import CourseProgress

from .models import Certificate
from .serializers import CertificateSerializer
from .tasks import generate_certificate_pdf

logger = logging.getLogger(__name__)


class MyCertificatesView(generics.ListAPIView):
    """List all certificates earned by the current user."""

    serializer_class = CertificateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Certificate.objects.filter(user=self.request.user).select_related("course")


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def generate_certificate(request, course_id):
    """Generate a certificate for a completed course."""
    user = request.user

    # Check if course is completed
    try:
        progress = CourseProgress.objects.get(user=user, course_id=course_id)
    except CourseProgress.DoesNotExist:
        return Response(
            {"success": False, "message": "No progress found for this course."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if not progress.is_completed:
        return Response(
            {"success": False, "message": f"Course not yet completed ({progress.completion_percentage}%)."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Check if certificate already exists
    existing = Certificate.objects.filter(user=user, course_id=course_id).first()
    if existing:
        return Response({
            "success": True,
            "message": "Certificate already exists.",
            "certificate": CertificateSerializer(existing).data,
        })

    # Calculate quiz average
    quiz_avg = (
        UserResponse.objects.filter(
            user=user,
            element__lesson__section__course_id=course_id,
            is_correct__isnull=False,
        ).aggregate(avg=Avg("score"))["avg"]
        or 0
    )

    # Create certificate
    cert = Certificate.objects.create(
        user=user,
        course_id=course_id,
        completion_date=progress.completed_at.date() if progress.completed_at else timezone.now().date(),
        quiz_average_score=quiz_avg,
    )

    # Queue PDF generation (async via Celery)
    generate_certificate_pdf.delay(cert.id)

    return Response({
        "success": True,
        "message": "Certificate generated! PDF will be available shortly.",
        "certificate": CertificateSerializer(cert).data,
    }, status=status.HTTP_201_CREATED)


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def verify_certificate(request, certificate_number):
    """Public endpoint to verify a certificate's authenticity."""
    try:
        cert = Certificate.objects.select_related("course", "user").get(
            certificate_number=certificate_number
        )
        if not cert.is_valid:
            return Response({
                "success": False,
                "message": "This certificate has been revoked.",
            }, status=status.HTTP_410_GONE)

        return Response({
            "success": True,
            "verified": True,
            "certificate": {
                "student_name": cert.student_name,
                "course_title": cert.course.title,
                "instructor_name": cert.instructor_name,
                "completion_date": cert.completion_date,
                "certificate_number": str(cert.certificate_number),
                "issued_at": cert.issued_at,
            },
        })
    except Certificate.DoesNotExist:
        return Response({
            "success": False,
            "verified": False,
            "message": "Certificate not found.",
        }, status=status.HTTP_404_NOT_FOUND)
