"""Course signals — recalculate aggregates on changes."""

from django.db import models
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import Enrollment, Lesson, Review


@receiver([post_save, post_delete], sender=Review)
def update_course_rating(sender, instance, **kwargs):
    """Recalculate course average rating and total reviews."""
    course = instance.course
    agg = course.reviews.aggregate(avg=models.Avg("rating"), count=models.Count("id"))
    course.avg_rating = agg["avg"] or 0.00
    course.total_reviews = agg["count"] or 0
    course.save(update_fields=["avg_rating", "total_reviews"])


@receiver(post_save, sender=Enrollment)
def update_course_student_count(sender, instance, created, **kwargs):
    """Update total students when someone enrolls."""
    if created:
        course = instance.course
        course.total_students = course.enrollments.filter(is_active=True).count()
        course.save(update_fields=["total_students"])


@receiver([post_save, post_delete], sender=Lesson)
def update_course_duration(sender, instance, **kwargs):
    """Recalculate course duration when lessons change."""
    course = instance.section.course
    course.recalculate_duration()
