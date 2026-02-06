"""Course admin configuration."""

from django.contrib import admin

from .models import Category, Course, Enrollment, Lesson, Review, Section


class SectionInline(admin.TabularInline):
    model = Section
    extra = 0
    ordering = ["order"]


class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 0
    ordering = ["order"]
    fields = ["title", "slug", "video_duration_seconds", "order", "is_free_preview", "is_published"]


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "parent", "is_active", "order"]
    list_filter = ["is_active"]
    search_fields = ["name"]
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ["title", "instructor", "category", "difficulty", "status", "price", "avg_rating", "total_students"]
    list_filter = ["status", "difficulty", "is_free", "is_featured", "category"]
    search_fields = ["title", "description", "instructor__email"]
    prepopulated_fields = {"slug": ("title",)}
    inlines = [SectionInline]
    raw_id_fields = ["instructor", "category"]


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ["title", "course", "order", "is_published"]
    list_filter = ["is_published"]
    inlines = [LessonInline]


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ["title", "section", "video_duration_seconds", "order", "is_free_preview", "is_published"]
    list_filter = ["is_published", "is_free_preview"]
    search_fields = ["title"]
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ["user", "course", "payment_type", "is_active", "enrolled_at"]
    list_filter = ["is_active", "payment_type"]
    raw_id_fields = ["user", "course"]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ["user", "course", "rating", "is_verified", "helpful_count", "created_at"]
    list_filter = ["rating", "is_verified"]
    raw_id_fields = ["user", "course"]
