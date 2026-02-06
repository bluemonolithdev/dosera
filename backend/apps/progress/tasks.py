"""Celery tasks for progress tracking."""

from celery import shared_task
from django.utils import timezone


@shared_task
def update_streaks():
    """Daily task: reset streaks for users who didn't learn yesterday."""
    from .models import LearningStreak

    yesterday = timezone.now().date() - timezone.timedelta(days=1)
    stale = LearningStreak.objects.filter(
        current_streak_days__gt=0,
        last_activity_date__lt=yesterday,
    )
    stale.update(current_streak_days=0)


@shared_task
def check_achievements(user_id):
    """Check and award achievements for a user."""
    from apps.courses.models import Enrollment

    from .models import Achievement, CourseProgress, LearningStreak, LessonProgress, UserAchievement

    achievements = Achievement.objects.all()

    for achievement in achievements:
        # Skip if already earned
        if UserAchievement.objects.filter(user_id=user_id, achievement=achievement).exists():
            continue

        earned = False

        if achievement.criteria_type == "courses_completed":
            count = CourseProgress.objects.filter(user_id=user_id, is_completed=True).count()
            earned = count >= achievement.criteria_value

        elif achievement.criteria_type == "streak_days":
            try:
                streak = LearningStreak.objects.get(user_id=user_id)
                earned = streak.current_streak_days >= achievement.criteria_value
            except LearningStreak.DoesNotExist:
                pass

        elif achievement.criteria_type == "lessons_completed":
            count = LessonProgress.objects.filter(user_id=user_id, is_completed=True).count()
            earned = count >= achievement.criteria_value

        elif achievement.criteria_type == "first_course":
            earned = CourseProgress.objects.filter(user_id=user_id, is_completed=True).exists()

        if earned:
            UserAchievement.objects.create(user_id=user_id, achievement=achievement)
