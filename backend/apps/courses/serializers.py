"""Course serializers."""

from rest_framework import serializers

from apps.users.serializers import UserListSerializer

from .models import Category, Course, Enrollment, Lesson, Review, Section


class CategorySerializer(serializers.ModelSerializer):
    subcategories = serializers.SerializerMethodField()
    course_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "description", "icon", "parent", "subcategories", "course_count"]

    def get_subcategories(self, obj):
        children = obj.subcategories.filter(is_active=True)
        return CategorySerializer(children, many=True).data

    def get_course_count(self, obj):
        return obj.courses.filter(status="published").count()


class LessonSerializer(serializers.ModelSerializer):
    """Lesson serializer — hides video_url for non-enrolled free-preview logic."""

    interactive_count = serializers.SerializerMethodField()

    class Meta:
        model = Lesson
        fields = [
            "id",
            "slug",
            "title",
            "description",
            "video_url",
            "video_duration_seconds",
            "order",
            "is_free_preview",
            "is_published",
            "resources",
            "interactive_count",
        ]

    def get_interactive_count(self, obj):
        return obj.interactive_elements.count()

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get("request")
        # Hide video URL if not enrolled and not free preview
        if request and request.user.is_authenticated:
            is_enrolled = Enrollment.objects.filter(
                user=request.user, course=instance.section.course, is_active=True
            ).exists()
            if not is_enrolled and not instance.is_free_preview:
                data["video_url"] = None
                data["resources"] = []
        elif not instance.is_free_preview:
            data["video_url"] = None
            data["resources"] = []
        return data


class LessonMinimalSerializer(serializers.ModelSerializer):
    """Minimal lesson for course detail listing."""

    class Meta:
        model = Lesson
        fields = ["id", "slug", "title", "video_duration_seconds", "order", "is_free_preview"]


class SectionSerializer(serializers.ModelSerializer):
    lessons = LessonMinimalSerializer(many=True, read_only=True)

    class Meta:
        model = Section
        fields = ["id", "title", "description", "order", "is_published", "lessons"]


class SectionWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Section
        fields = ["id", "title", "description", "order", "is_published"]


class CourseListSerializer(serializers.ModelSerializer):
    """Minimal course for catalog/list views."""

    instructor_name = serializers.CharField(source="instructor.full_name", read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True, default=None)

    class Meta:
        model = Course
        fields = [
            "id",
            "slug",
            "title",
            "short_description",
            "thumbnail",
            "instructor",
            "instructor_name",
            "category",
            "category_name",
            "difficulty",
            "price",
            "is_free",
            "avg_rating",
            "total_reviews",
            "total_students",
            "total_duration_minutes",
            "created_at",
        ]


class CourseDetailSerializer(serializers.ModelSerializer):
    """Full course detail with sections, lessons, and instructor info."""

    instructor_info = UserListSerializer(source="instructor", read_only=True)
    category_info = CategorySerializer(source="category", read_only=True)
    sections = SectionSerializer(many=True, read_only=True)
    is_enrolled = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = [
            "id",
            "slug",
            "title",
            "description",
            "short_description",
            "instructor",
            "instructor_info",
            "category",
            "category_info",
            "difficulty",
            "language",
            "thumbnail",
            "promo_video_url",
            "price",
            "is_free",
            "status",
            "is_featured",
            "requirements",
            "what_youll_learn",
            "tags",
            "avg_rating",
            "total_reviews",
            "total_students",
            "total_duration_minutes",
            "section_count",
            "lesson_count",
            "sections",
            "is_enrolled",
            "created_at",
            "updated_at",
        ]

    def get_is_enrolled(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return Enrollment.objects.filter(user=request.user, course=obj, is_active=True).exists()
        return False


class CourseWriteSerializer(serializers.ModelSerializer):
    """Create/update course (instructors only)."""

    class Meta:
        model = Course
        fields = [
            "title",
            "description",
            "short_description",
            "category",
            "difficulty",
            "language",
            "thumbnail",
            "promo_video_url",
            "price",
            "is_free",
            "requirements",
            "what_youll_learn",
            "tags",
        ]

    def create(self, validated_data):
        validated_data["instructor"] = self.context["request"].user
        return super().create(validated_data)


class LessonWriteSerializer(serializers.ModelSerializer):
    """Create/update a lesson."""

    class Meta:
        model = Lesson
        fields = [
            "section",
            "title",
            "description",
            "video_url",
            "video_duration_seconds",
            "order",
            "is_free_preview",
            "is_published",
            "resources",
        ]


class EnrollmentSerializer(serializers.ModelSerializer):
    course_info = CourseListSerializer(source="course", read_only=True)

    class Meta:
        model = Enrollment
        fields = ["id", "course", "course_info", "payment_type", "is_active", "enrolled_at"]
        read_only_fields = ["id", "enrolled_at", "is_active"]


class ReviewSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.full_name", read_only=True)

    class Meta:
        model = Review
        fields = ["id", "user", "user_name", "course", "rating", "title", "content", "is_verified", "helpful_count", "created_at"]
        read_only_fields = ["id", "user", "is_verified", "helpful_count", "created_at"]

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        # Mark as verified if user completed >50% of course
        return super().create(validated_data)


class ReviewWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ["course", "rating", "title", "content"]

    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError("Rating must be between 1 and 5.")
        return value

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        return super().create(validated_data)
