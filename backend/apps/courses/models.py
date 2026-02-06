"""Course models for Dosera."""

from django.conf import settings
from django.db import models
from django.utils.text import slugify

from utils.mixins import SlugMixin, TimestampMixin


class Category(SlugMixin, TimestampMixin):
    """Course category with optional parent for sub-categories."""

    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text="Icon class name or emoji")
    parent = models.ForeignKey(
        "self", on_delete=models.CASCADE, null=True, blank=True, related_name="subcategories"
    )
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"
        ordering = ["order", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Course(SlugMixin, TimestampMixin):
    """A course with sections and lessons."""

    class Difficulty(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        REVIEW = "review", "In Review"
        PUBLISHED = "published", "Published"
        ARCHIVED = "archived", "Archived"

    title = models.CharField(max_length=255)
    description = models.TextField()
    short_description = models.CharField(max_length=500, blank=True)
    instructor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="taught_courses"
    )
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name="courses")
    difficulty = models.CharField(max_length=20, choices=Difficulty.choices, default=Difficulty.BEGINNER)
    language = models.CharField(max_length=10, default="en")
    thumbnail = models.ImageField(upload_to="course_thumbnails/", blank=True, null=True)
    promo_video_url = models.URLField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    is_free = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    is_featured = models.BooleanField(default=False)
    requirements = models.JSONField(default=list, blank=True, help_text="Prerequisites list")
    what_youll_learn = models.JSONField(default=list, blank=True, help_text="Learning outcomes")
    tags = models.JSONField(default=list, blank=True)
    avg_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    total_reviews = models.PositiveIntegerField(default=0)
    total_students = models.PositiveIntegerField(default=0)
    total_duration_minutes = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Course"
        verbose_name_plural = "Courses"
        indexes = [
            models.Index(fields=["status", "-created_at"]),
            models.Index(fields=["category"]),
            models.Index(fields=["instructor"]),
            models.Index(fields=["difficulty"]),
            models.Index(fields=["-avg_rating"]),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
            # Ensure uniqueness
            original = self.slug
            counter = 1
            while Course.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
                self.slug = f"{original}-{counter}"
                counter += 1
        super().save(*args, **kwargs)

    @property
    def is_published(self):
        return self.status == self.Status.PUBLISHED

    @property
    def section_count(self):
        return self.sections.count()

    @property
    def lesson_count(self):
        return Lesson.objects.filter(section__course=self).count()

    def recalculate_duration(self):
        """Recalculate total duration from all lessons."""
        total_seconds = (
            Lesson.objects.filter(section__course=self).aggregate(total=models.Sum("video_duration_seconds"))["total"]
            or 0
        )
        self.total_duration_minutes = total_seconds // 60
        self.save(update_fields=["total_duration_minutes"])


class Section(TimestampMixin):
    """A section within a course, containing ordered lessons."""

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="sections")
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["order"]
        verbose_name = "Section"
        verbose_name_plural = "Sections"
        unique_together = ["course", "order"]

    def __str__(self):
        return f"{self.course.title} → {self.title}"


class Lesson(SlugMixin, TimestampMixin):
    """A single lesson within a section."""

    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name="lessons")
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    video_url = models.URLField(blank=True, help_text="Mux playback URL or HLS manifest")
    video_duration_seconds = models.PositiveIntegerField(default=0)
    order = models.PositiveIntegerField(default=0)
    is_free_preview = models.BooleanField(default=False)
    is_published = models.BooleanField(default=True)
    resources = models.JSONField(
        default=list,
        blank=True,
        help_text='Downloadable files: [{"name": "...", "url": "...", "type": "pdf"}]',
    )

    class Meta:
        ordering = ["order"]
        verbose_name = "Lesson"
        verbose_name_plural = "Lessons"
        unique_together = ["section", "order"]

    def __str__(self):
        return f"{self.section.course.title} → {self.title}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
            original = self.slug
            counter = 1
            while Lesson.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
                self.slug = f"{original}-{counter}"
                counter += 1
        super().save(*args, **kwargs)

    @property
    def course(self):
        return self.section.course


class Enrollment(TimestampMixin):
    """Track user enrollment in courses."""

    class PaymentType(models.TextChoices):
        SUBSCRIPTION = "subscription", "Subscription"
        ONE_TIME = "one_time", "One-Time Purchase"
        FREE = "free", "Free"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    payment_type = models.CharField(max_length=20, choices=PaymentType.choices, default=PaymentType.FREE)
    is_active = models.BooleanField(default=True)
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ["user", "course"]
        ordering = ["-enrolled_at"]
        verbose_name = "Enrollment"
        verbose_name_plural = "Enrollments"

    def __str__(self):
        return f"{self.user.email} → {self.course.title}"


class Review(TimestampMixin):
    """Course rating and review."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reviews")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="reviews")
    rating = models.PositiveSmallIntegerField(help_text="1-5 stars")
    title = models.CharField(max_length=200, blank=True)
    content = models.TextField(blank=True)
    is_verified = models.BooleanField(default=False)
    helpful_count = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ["user", "course"]
        ordering = ["-created_at"]
        verbose_name = "Review"
        verbose_name_plural = "Reviews"

    def __str__(self):
        return f"{self.user.email} rated {self.course.title}: {self.rating}★"

    def save(self, *args, **kwargs):
        if self.rating < 1:
            self.rating = 1
        elif self.rating > 5:
            self.rating = 5
        super().save(*args, **kwargs)
