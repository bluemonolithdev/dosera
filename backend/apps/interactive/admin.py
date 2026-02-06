"""Interactive admin configuration."""

from django.contrib import admin

from .models import CodeChallenge, InteractiveElement, PauseQuestion, QuizQuestion, UserResponse


class QuizQuestionInline(admin.TabularInline):
    model = QuizQuestion
    extra = 0


class CodeChallengeInline(admin.StackedInline):
    model = CodeChallenge
    extra = 0
    max_num = 1


class PauseQuestionInline(admin.StackedInline):
    model = PauseQuestion
    extra = 0
    max_num = 1


@admin.register(InteractiveElement)
class InteractiveElementAdmin(admin.ModelAdmin):
    list_display = ["title", "lesson", "element_type", "trigger_timestamp_seconds", "is_required", "points"]
    list_filter = ["element_type", "is_required"]
    search_fields = ["title", "lesson__title"]
    inlines = [QuizQuestionInline, CodeChallengeInline, PauseQuestionInline]


@admin.register(UserResponse)
class UserResponseAdmin(admin.ModelAdmin):
    list_display = ["user", "element", "is_correct", "score", "attempts", "submitted_at"]
    list_filter = ["is_correct"]
    raw_id_fields = ["user", "element", "question"]
