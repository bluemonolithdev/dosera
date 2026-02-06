"""Certificate models."""

import uuid

from django.conf import settings
from django.db import models

from utils.mixins import TimestampMixin


class Certificate(TimestampMixin):
    """Completion certificate for a course."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="certificates")
    course = models.ForeignKey("courses.Course", on_delete=models.CASCADE, related_name="certificates")
    certificate_number = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    issued_at = models.DateTimeField(auto_now_add=True)
    pdf_url = models.URLField(blank=True, help_text="S3/storage URL for generated PDF")
    is_valid = models.BooleanField(default=True)
    student_name = models.CharField(max_length=300, blank=True, help_text="Name as printed on certificate")
    instructor_name = models.CharField(max_length=300, blank=True)
    completion_date = models.DateField(null=True, blank=True)
    quiz_average_score = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)

    class Meta:
        unique_together = ["user", "course"]
        ordering = ["-issued_at"]
        verbose_name = "Certificate"
        verbose_name_plural = "Certificates"

    def __str__(self):
        return f"Certificate {self.certificate_number} — {self.user.email} / {self.course.title}"

    @property
    def verification_url(self):
        return f"{settings.FRONTEND_URL}/verify/{self.certificate_number}"

    def save(self, *args, **kwargs):
        if not self.student_name:
            self.student_name = self.user.full_name
        if not self.instructor_name:
            self.instructor_name = self.course.instructor.full_name
        super().save(*args, **kwargs)
