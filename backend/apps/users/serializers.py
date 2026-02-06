"""User serializers."""

from dj_rest_auth.registration.serializers import RegisterSerializer
from rest_framework import serializers

from .models import InstructorProfile, User, UserProfile


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = [
            "phone",
            "website",
            "linkedin_url",
            "github_url",
            "twitter_url",
            "learning_goals",
            "preferred_categories",
            "weekly_learning_goal_hours",
        ]


class InstructorProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = InstructorProfile
        fields = [
            "headline",
            "specializations",
            "total_students",
            "total_courses",
            "avg_rating",
            "is_verified",
        ]
        read_only_fields = ["total_students", "total_courses", "avg_rating", "is_verified"]


class UserSerializer(serializers.ModelSerializer):
    """Full user serializer with nested profiles."""

    profile = UserProfileSerializer(read_only=True)
    instructor_profile = InstructorProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "role",
            "avatar",
            "bio",
            "timezone",
            "is_email_verified",
            "date_joined",
            "profile",
            "instructor_profile",
        ]
        read_only_fields = ["id", "email", "is_email_verified", "date_joined"]


class UserListSerializer(serializers.ModelSerializer):
    """Minimal user serializer for lists."""

    class Meta:
        model = User
        fields = ["id", "email", "first_name", "last_name", "full_name", "role", "avatar"]
        read_only_fields = fields


class CustomRegisterSerializer(RegisterSerializer):
    """Extended registration with name and role."""

    username = None  # Remove username
    first_name = serializers.CharField(required=True, max_length=150)
    last_name = serializers.CharField(required=True, max_length=150)
    role = serializers.ChoiceField(choices=["student", "instructor"], default="student")

    def get_cleaned_data(self):
        data = super().get_cleaned_data()
        data["first_name"] = self.validated_data.get("first_name", "")
        data["last_name"] = self.validated_data.get("last_name", "")
        data["role"] = self.validated_data.get("role", "student")
        return data

    def save(self, request):
        user = super().save(request)
        user.first_name = self.cleaned_data.get("first_name")
        user.last_name = self.cleaned_data.get("last_name")
        user.role = self.cleaned_data.get("role")
        user.save()
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    """Update user profile fields."""

    profile = UserProfileSerializer(required=False)

    class Meta:
        model = User
        fields = ["first_name", "last_name", "bio", "timezone", "avatar", "profile"]

    def update(self, instance, validated_data):
        profile_data = validated_data.pop("profile", None)
        instance = super().update(instance, validated_data)
        if profile_data:
            profile, _ = UserProfile.objects.get_or_create(user=instance)
            for attr, value in profile_data.items():
                setattr(profile, attr, value)
            profile.save()
        return instance


class InstructorUpdateSerializer(serializers.ModelSerializer):
    """Update instructor-specific fields."""

    class Meta:
        model = InstructorProfile
        fields = ["headline", "specializations", "payout_email"]


class ChangePasswordSerializer(serializers.Serializer):
    """Change password for authenticated user."""

    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, min_length=8)

    def validate_old_password(self, value):
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect.")
        return value
