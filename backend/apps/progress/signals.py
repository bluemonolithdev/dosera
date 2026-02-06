"""Progress signals — auto-update course progress when lesson progress changes."""

from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import CourseProgress, LearningStreak, LessonProgress


@receiver(post_save, sender=LessonProgress)
def update_course_progress(sender, instance, **kwargs):
    """Recalculate course progress when a lesson is completed."""
    course = instance.lesson.section.course
    progress, _ = CourseProgress.objects.get_or_create(user=instance.user, course=course)
    progress.recalculate()

    # Update learning streak
    streak, _ = LearningStreak.objects.get_or_create(user=instance.user)
    streak.record_activity()
