"""Certificate serializers."""

from rest_framework import serializers

from .models import Certificate


class CertificateSerializer(serializers.ModelSerializer):
    course_title = serializers.CharField(source="course.title", read_only=True)
    verification_url = serializers.CharField(read_only=True)

    class Meta:
        model = Certificate
        fields = [
            "id",
            "certificate_number",
            "course",
            "course_title",
            "student_name",
            "instructor_name",
            "completion_date",
            "quiz_average_score",
            "issued_at",
            "pdf_url",
            "verification_url",
            "is_valid",
        ]
        read_only_fields = fields


class VerifyCertificateSerializer(serializers.Serializer):
    """Public certificate verification."""

    certificate_number = serializers.UUIDField()
