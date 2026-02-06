"""Progress admin configuration."""

from django.contrib import admin

from .models import Achievement, CourseProgress, LearningStreak, LessonProgress, UserAchievement


@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    list_display = ["user", "lesson", "watch_position_seconds", "is_completed", "last_watched_at"]
    list_filter = ["is_completed"]
    raw_id_fields = ["user", "lesson"]


@admin.register(CourseProgress)
class CourseProgressAdmin(admin.ModelAdmin):
    list_display = ["user", "course", "completion_percentage", "is_completed", "last_activity_at"]
    list_filter = ["is_completed"]
    raw_id_fields = ["user", "course"]


@admin.register(LearningStreak)
class LearningStreakAdmin(admin.ModelAdmin):
    list_display = ["user", "current_streak_days", "longest_streak_days", "last_activity_date"]
    raw_id_fields = ["user"]


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ["name", "icon", "criteria_type", "criteria_value"]
    prepopulated_fields = {"slug": ("name",)}


@admin.register(UserAchievement)
class UserAchievementAdmin(admin.ModelAdmin):
    list_display = ["user", "achievement", "earned_at"]
    raw_id_fields = ["user"]
