"""Progress tracking models."""

from django.conf import settings
from django.db import models
from django.utils import timezone

from utils.mixins import TimestampMixin


class LessonProgress(TimestampMixin):
    """Track a user's progress through a single lesson."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="lesson_progress")
    lesson = models.ForeignKey("courses.Lesson", on_delete=models.CASCADE, related_name="student_progress")
    watch_position_seconds = models.PositiveIntegerField(default=0, help_text="Last watched position")
    total_watch_time_seconds = models.PositiveIntegerField(default=0)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    last_watched_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ["user", "lesson"]
        verbose_name = "Lesson Progress"
        verbose_name_plural = "Lesson Progress"
        indexes = [
            models.Index(fields=["user", "lesson"]),
        ]

    def __str__(self):
        pct = (
            round(self.watch_position_seconds / self.lesson.video_duration_seconds * 100)
            if self.lesson.video_duration_seconds
            else 0
        )
        return f"{self.user.email} → {self.lesson.title} ({pct}%)"

    def mark_complete(self):
        """Mark this lesson as completed."""
        if not self.is_completed:
            self.is_completed = True
            self.completed_at = timezone.now()
            self.save(update_fields=["is_completed", "completed_at"])


class CourseProgress(TimestampMixin):
    """Aggregate progress for a user across all lessons in a course."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="course_progress")
    course = models.ForeignKey("courses.Course", on_delete=models.CASCADE, related_name="student_progress")
    completed_lessons_count = models.PositiveIntegerField(default=0)
    total_lessons_count = models.PositiveIntegerField(default=0)
    completion_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    last_activity_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ["user", "course"]
        verbose_name = "Course Progress"
        verbose_name_plural = "Course Progress"
        indexes = [
            models.Index(fields=["user", "course"]),
            models.Index(fields=["user", "-last_activity_at"]),
        ]

    def __str__(self):
        return f"{self.user.email} → {self.course.title} ({self.completion_percentage}%)"

    def recalculate(self):
        """Recalculate completion stats from lesson progress."""
        from apps.courses.models import Lesson

        total = Lesson.objects.filter(section__course=self.course, is_published=True).count()
        completed = LessonProgress.objects.filter(
            user=self.user, lesson__section__course=self.course, is_completed=True
        ).count()

        self.total_lessons_count = total
        self.completed_lessons_count = completed
        self.completion_percentage = round((completed / total * 100), 2) if total > 0 else 0

        if self.completion_percentage >= 100 and not self.is_completed:
            self.is_completed = True
            self.completed_at = timezone.now()

        self.save()


class LearningStreak(models.Model):
    """Track daily learning streaks."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="streak")
    current_streak_days = models.PositiveIntegerField(default=0)
    longest_streak_days = models.PositiveIntegerField(default=0)
    last_activity_date = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name = "Learning Streak"
        verbose_name_plural = "Learning Streaks"

    def __str__(self):
        return f"{self.user.email}: {self.current_streak_days}d streak"

    def record_activity(self):
        """Update streak based on today's activity."""
        today = timezone.now().date()
        if self.last_activity_date == today:
            return  # Already recorded today

        if self.last_activity_date and (today - self.last_activity_date).days == 1:
            self.current_streak_days += 1
        elif self.last_activity_date and (today - self.last_activity_date).days > 1:
            self.current_streak_days = 1  # Streak broken
        else:
            self.current_streak_days = 1  # First activity

        if self.current_streak_days > self.longest_streak_days:
            self.longest_streak_days = self.current_streak_days

        self.last_activity_date = today
        self.save()


class Achievement(TimestampMixin):
    """Platform achievements/badges."""

    class CriteriaType(models.TextChoices):
        COURSES_COMPLETED = "courses_completed", "Courses Completed"
        STREAK_DAYS = "streak_days", "Streak Days"
        LESSONS_COMPLETED = "lessons_completed", "Lessons Completed"
        QUIZZES_PERFECT = "quizzes_perfect", "Perfect Quiz Scores"
        FIRST_COURSE = "first_course", "First Course Completed"
        FIRST_REVIEW = "first_review", "First Review Written"

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    icon = models.CharField(max_length=50, help_text="Emoji or icon class")
    criteria_type = models.CharField(max_length=30, choices=CriteriaType.choices)
    criteria_value = models.PositiveIntegerField(default=1, help_text="Threshold to earn achievement")

    class Meta:
        ordering = ["criteria_value"]
        verbose_name = "Achievement"
        verbose_name_plural = "Achievements"

    def __str__(self):
        return f"{self.icon} {self.name}"


class UserAchievement(models.Model):
    """Tracks which achievements a user has earned."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="achievements")
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE, related_name="earned_by")
    earned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ["user", "achievement"]
        ordering = ["-earned_at"]
        verbose_name = "User Achievement"
        verbose_name_plural = "User Achievements"

    def __str__(self):
        return f"{self.user.email} earned {self.achievement.name}"
