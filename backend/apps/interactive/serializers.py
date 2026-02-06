"""Interactive element serializers."""

from rest_framework import serializers

from .models import CodeChallenge, InteractiveElement, PauseQuestion, QuizQuestion, UserResponse


class QuizQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizQuestion
        fields = ["id", "question_text", "question_type", "options", "order"]
        # Note: correct_answer and explanation are NOT included — sent only after answering


class QuizQuestionDetailSerializer(serializers.ModelSerializer):
    """Full detail including correct answer — sent after submission."""

    class Meta:
        model = QuizQuestion
        fields = ["id", "question_text", "question_type", "options", "correct_answer", "explanation", "order"]


class QuizQuestionWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizQuestion
        fields = ["id", "element", "question_text", "question_type", "options", "correct_answer", "explanation", "order"]


class CodeChallengeSerializer(serializers.ModelSerializer):
    class Meta:
        model = CodeChallenge
        fields = [
            "id",
            "language",
            "instructions",
            "starter_code",
            "test_cases",
            "hints",
            "time_limit_seconds",
        ]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        # Hide hidden test cases and solution
        data["test_cases"] = [tc for tc in data["test_cases"] if not tc.get("is_hidden")]
        return data


class CodeChallengeWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = CodeChallenge
        fields = [
            "id",
            "element",
            "language",
            "instructions",
            "starter_code",
            "solution_code",
            "test_cases",
            "hints",
            "time_limit_seconds",
        ]


class PauseQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PauseQuestion
        fields = ["id", "question_text", "discussion_prompt"]
        # suggested_answer hidden until student submits reflection


class PauseQuestionWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = PauseQuestion
        fields = ["id", "element", "question_text", "suggested_answer", "discussion_prompt"]


class InteractiveElementSerializer(serializers.ModelSerializer):
    """Full interactive element with nested type-specific data."""

    quiz_questions = QuizQuestionSerializer(many=True, read_only=True)
    code_challenge = CodeChallengeSerializer(read_only=True)
    pause_question = PauseQuestionSerializer(read_only=True)

    class Meta:
        model = InteractiveElement
        fields = [
            "id",
            "lesson",
            "element_type",
            "trigger_timestamp_seconds",
            "title",
            "description",
            "order",
            "is_required",
            "points",
            "quiz_questions",
            "code_challenge",
            "pause_question",
        ]


class InteractiveElementWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = InteractiveElement
        fields = [
            "id",
            "lesson",
            "element_type",
            "trigger_timestamp_seconds",
            "title",
            "description",
            "order",
            "is_required",
            "points",
        ]


class UserResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserResponse
        fields = [
            "id",
            "element",
            "question",
            "response_data",
            "is_correct",
            "score",
            "attempts",
            "time_spent_seconds",
            "submitted_at",
        ]
        read_only_fields = ["id", "is_correct", "score", "attempts", "submitted_at"]


class SubmitQuizResponseSerializer(serializers.Serializer):
    """Submit answers to a quiz."""

    question_id = serializers.IntegerField()
    answer = serializers.JSONField(help_text='Selected option(s): "a" or ["a","c"]')
    time_spent_seconds = serializers.IntegerField(default=0, min_value=0)


class SubmitCodeResponseSerializer(serializers.Serializer):
    """Submit code for a challenge."""

    code = serializers.CharField()
    language = serializers.CharField()
    time_spent_seconds = serializers.IntegerField(default=0, min_value=0)


class SubmitPauseResponseSerializer(serializers.Serializer):
    """Submit reflection for a pause question."""

    reflection = serializers.CharField()
    time_spent_seconds = serializers.IntegerField(default=0, min_value=0)
