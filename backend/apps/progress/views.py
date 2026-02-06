"""Progress tracking views."""

from django.db.models import Sum
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from apps.courses.models import Enrollment
from apps.interactive.models import UserResponse

from .models import (
    Achievement,
    CourseProgress,
    LearningStreak,
    LessonProgress,
    UserAchievement,
)
from .serializers import (
    CourseProgressSerializer,
    LearningStatsSerializer,
    LearningStreakSerializer,
    LessonProgressSerializer,
    UpdateWatchPositionSerializer,
    UserAchievementSerializer,
)


class CourseProgressListView(generics.ListAPIView):
    """List progress for all enrolled courses."""

    serializer_class = CourseProgressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return CourseProgress.objects.filter(user=self.request.user).select_related("course")


class CourseProgressDetailView(generics.RetrieveAPIView):
    """Get detailed progress for a specific course."""

    serializer_class = CourseProgressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        progress, _ = CourseProgress.objects.get_or_create(
            user=self.request.user,
            course_id=self.kwargs["course_id"],
        )
        progress.recalculate()
        return progress


class LessonProgressListView(generics.ListAPIView):
    """List lesson progress for a course."""

    serializer_class = LessonProgressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return LessonProgress.objects.filter(
            user=self.request.user,
            lesson__section__course_id=self.kwargs["course_id"],
        ).select_related("lesson")


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def update_watch_position(request):
    """Update the watch position for a lesson (called periodically by video player)."""
    serializer = UpdateWatchPositionSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    lesson_id = serializer.validated_data["lesson_id"]
    position = serializer.validated_data["position_seconds"]
    total_duration = serializer.validated_data.get("total_duration_seconds")

    progress, created = LessonProgress.objects.get_or_create(
        user=request.user,
        lesson_id=lesson_id,
    )

    progress.watch_position_seconds = position
    progress.total_watch_time_seconds += 5  # Assume 5-second update interval
    progress.last_watched_at = timezone.now()

    # Auto-complete if watched 95%+ of video
    if total_duration and total_duration > 0:
        if position / total_duration >= 0.95 and not progress.is_completed:
            progress.is_completed = True
            progress.completed_at = timezone.now()

    progress.save()

    return Response({
        "success": True,
        "is_completed": progress.is_completed,
        "watch_position": progress.watch_position_seconds,
    })


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def mark_lesson_complete(request, lesson_id):
    """Manually mark a lesson as complete."""
    progress, _ = LessonProgress.objects.get_or_create(user=request.user, lesson_id=lesson_id)
    progress.mark_complete()
    return Response({"success": True, "message": "Lesson marked complete."})


class StreakView(generics.RetrieveAPIView):
    """Get current user's learning streak."""

    serializer_class = LearningStreakSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        streak, _ = LearningStreak.objects.get_or_create(user=self.request.user)
        return streak


class UserAchievementsView(generics.ListAPIView):
    """List user's earned achievements."""

    serializer_class = UserAchievementSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return UserAchievement.objects.filter(user=self.request.user).select_related("achievement")


@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def learning_stats(request):
    """Get aggregated learning statistics for the dashboard."""
    user = request.user

    total_enrolled = Enrollment.objects.filter(user=user, is_active=True).count()
    total_completed = CourseProgress.objects.filter(user=user, is_completed=True).count()
    total_lessons = LessonProgress.objects.filter(user=user, is_completed=True).count()
    total_watch = (
        LessonProgress.objects.filter(user=user).aggregate(total=Sum("total_watch_time_seconds"))["total"] or 0
    )
    total_points = UserResponse.objects.filter(user=user).aggregate(total=Sum("score"))["total"] or 0

    streak, _ = LearningStreak.objects.get_or_create(user=user)
    achievements_count = UserAchievement.objects.filter(user=user).count()

    data = {
        "total_courses_enrolled": total_enrolled,
        "total_courses_completed": total_completed,
        "total_lessons_completed": total_lessons,
        "total_watch_time_minutes": total_watch // 60,
        "current_streak": streak.current_streak_days,
        "longest_streak": streak.longest_streak_days,
        "achievements_count": achievements_count,
        "total_points": total_points,
    }

    serializer = LearningStatsSerializer(data)
    return Response({"success": True, "stats": serializer.data})
