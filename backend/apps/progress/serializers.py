"""Progress serializers."""

from rest_framework import serializers

from .models import Achievement, CourseProgress, LearningStreak, LessonProgress, UserAchievement


class LessonProgressSerializer(serializers.ModelSerializer):
    lesson_title = serializers.CharField(source="lesson.title", read_only=True)

    class Meta:
        model = LessonProgress
        fields = [
            "id",
            "lesson",
            "lesson_title",
            "watch_position_seconds",
            "total_watch_time_seconds",
            "is_completed",
            "completed_at",
            "last_watched_at",
        ]
        read_only_fields = ["id", "is_completed", "completed_at", "last_watched_at"]


class UpdateWatchPositionSerializer(serializers.Serializer):
    """Update video watch position."""

    lesson_id = serializers.IntegerField()
    position_seconds = serializers.IntegerField(min_value=0)
    total_duration_seconds = serializers.IntegerField(min_value=0, required=False)


class CourseProgressSerializer(serializers.ModelSerializer):
    course_title = serializers.CharField(source="course.title", read_only=True)
    course_slug = serializers.CharField(source="course.slug", read_only=True)

    class Meta:
        model = CourseProgress
        fields = [
            "id",
            "course",
            "course_title",
            "course_slug",
            "completed_lessons_count",
            "total_lessons_count",
            "completion_percentage",
            "is_completed",
            "completed_at",
            "started_at",
            "last_activity_at",
        ]
        read_only_fields = fields


class LearningStreakSerializer(serializers.ModelSerializer):
    class Meta:
        model = LearningStreak
        fields = ["current_streak_days", "longest_streak_days", "last_activity_date"]
        read_only_fields = fields


class AchievementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Achievement
        fields = ["id", "name", "slug", "description", "icon", "criteria_type", "criteria_value"]


class UserAchievementSerializer(serializers.ModelSerializer):
    achievement = AchievementSerializer(read_only=True)

    class Meta:
        model = UserAchievement
        fields = ["id", "achievement", "earned_at"]


class LearningStatsSerializer(serializers.Serializer):
    """Aggregated learning statistics for dashboard."""

    total_courses_enrolled = serializers.IntegerField()
    total_courses_completed = serializers.IntegerField()
    total_lessons_completed = serializers.IntegerField()
    total_watch_time_minutes = serializers.IntegerField()
    current_streak = serializers.IntegerField()
    longest_streak = serializers.IntegerField()
    achievements_count = serializers.IntegerField()
    total_points = serializers.IntegerField()
