"""User models for Dosera."""

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models

from utils.mixins import TimestampMixin


class UserManager(BaseUserManager):
    """Custom manager for email-based authentication."""

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required.")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", "admin")
        return self.create_user(email, password, **extra_fields)


class User(AbstractUser, TimestampMixin):
    """Custom user with email login and roles."""

    class Role(models.TextChoices):
        STUDENT = "student", "Student"
        INSTRUCTOR = "instructor", "Instructor"
        ADMIN = "admin", "Admin"

    username = None  # Remove username field
    email = models.EmailField("email address", unique=True, db_index=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.STUDENT)
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    bio = models.TextField(max_length=1000, blank=True)
    timezone = models.CharField(max_length=50, default="UTC")
    is_email_verified = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    class Meta:
        ordering = ["-date_joined"]
        verbose_name = "User"
        verbose_name_plural = "Users"
        indexes = [
            models.Index(fields=["email"]),
            models.Index(fields=["role"]),
        ]

    def __str__(self):
        return self.email

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.email

    @property
    def is_student(self):
        return self.role == self.Role.STUDENT

    @property
    def is_instructor(self):
        return self.role == self.Role.INSTRUCTOR

    @property
    def is_admin_user(self):
        return self.role == self.Role.ADMIN


class UserProfile(TimestampMixin):
    """Extended profile for all users."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    phone = models.CharField(max_length=20, blank=True)
    website = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    github_url = models.URLField(blank=True)
    twitter_url = models.URLField(blank=True)
    learning_goals = models.TextField(blank=True, help_text="What do you want to learn?")
    preferred_categories = models.JSONField(default=list, blank=True)
    weekly_learning_goal_hours = models.PositiveIntegerField(default=5)

    class Meta:
        verbose_name = "User Profile"
        verbose_name_plural = "User Profiles"

    def __str__(self):
        return f"Profile: {self.user.email}"


class InstructorProfile(TimestampMixin):
    """Extended profile for instructors."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="instructor_profile")
    headline = models.CharField(max_length=200, blank=True, help_text="e.g. Senior Python Developer & Educator")
    specializations = models.JSONField(default=list, blank=True)
    total_students = models.PositiveIntegerField(default=0)
    total_courses = models.PositiveIntegerField(default=0)
    avg_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    stripe_connect_id = models.CharField(max_length=100, blank=True)
    payout_email = models.EmailField(blank=True)
    is_verified = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Instructor Profile"
        verbose_name_plural = "Instructor Profiles"

    def __str__(self):
        return f"Instructor: {self.user.email}"
