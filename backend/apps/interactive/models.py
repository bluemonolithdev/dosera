"""Interactive element models — the heart of Dosera."""

from django.conf import settings
from django.db import models

from utils.mixins import TimestampMixin


class InteractiveElement(TimestampMixin):
    """An interactive pause-point in a video lesson."""

    class ElementType(models.TextChoices):
        QUIZ = "quiz", "Quiz"
        CODE_CHALLENGE = "code_challenge", "Code Challenge"
        PAUSE_QUESTION = "pause_question", "Pause & Reflect"
        POLL = "poll", "Poll"

    lesson = models.ForeignKey(
        "courses.Lesson", on_delete=models.CASCADE, related_name="interactive_elements"
    )
    element_type = models.CharField(max_length=20, choices=ElementType.choices)
    trigger_timestamp_seconds = models.PositiveIntegerField(
        help_text="Video timestamp (seconds) where this element triggers"
    )
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0, help_text="Order within same timestamp")
    is_required = models.BooleanField(default=False, help_text="Must complete to continue video")
    points = models.PositiveIntegerField(default=10)

    class Meta:
        ordering = ["trigger_timestamp_seconds", "order"]
        verbose_name = "Interactive Element"
        verbose_name_plural = "Interactive Elements"
        indexes = [
            models.Index(fields=["lesson", "trigger_timestamp_seconds"]),
        ]

    def __str__(self):
        return f"[{self.get_element_type_display()}] {self.title} @ {self.trigger_timestamp_seconds}s"


class QuizQuestion(TimestampMixin):
    """A quiz question linked to an InteractiveElement."""

    class QuestionType(models.TextChoices):
        MULTIPLE_CHOICE = "multiple_choice", "Multiple Choice"
        TRUE_FALSE = "true_false", "True/False"
        FILL_BLANK = "fill_blank", "Fill in the Blank"
        MULTI_SELECT = "multi_select", "Multi-Select"

    element = models.ForeignKey(
        InteractiveElement, on_delete=models.CASCADE, related_name="quiz_questions"
    )
    question_text = models.TextField()
    question_type = models.CharField(max_length=20, choices=QuestionType.choices)
    options = models.JSONField(
        default=list,
        help_text='[{"id": "a", "text": "Option A"}, ...]',
    )
    correct_answer = models.JSONField(
        help_text='Single value "a" or list ["a","c"] for multi-select',
    )
    explanation = models.TextField(blank=True, help_text="Shown after answering")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        verbose_name = "Quiz Question"
        verbose_name_plural = "Quiz Questions"

    def __str__(self):
        return f"Q{self.order}: {self.question_text[:60]}"


class CodeChallenge(TimestampMixin):
    """A coding challenge linked to an InteractiveElement."""

    class Language(models.TextChoices):
        PYTHON = "python", "Python"
        JAVASCRIPT = "javascript", "JavaScript"
        TYPESCRIPT = "typescript", "TypeScript"
        JAVA = "java", "Java"
        CPP = "cpp", "C++"
        GO = "go", "Go"
        RUST = "rust", "Rust"
        SQL = "sql", "SQL"
        HTML_CSS = "html_css", "HTML/CSS"

    element = models.OneToOneField(
        InteractiveElement, on_delete=models.CASCADE, related_name="code_challenge"
    )
    language = models.CharField(max_length=20, choices=Language.choices)
    instructions = models.TextField(help_text="What the student needs to do")
    starter_code = models.TextField(blank=True, help_text="Pre-filled code in the editor")
    solution_code = models.TextField(help_text="Reference solution")
    test_cases = models.JSONField(
        default=list,
        help_text='[{"input": "...", "expected_output": "...", "is_hidden": false}]',
    )
    hints = models.JSONField(default=list, help_text='["Hint 1", "Hint 2", ...]')
    time_limit_seconds = models.PositiveIntegerField(default=300)

    class Meta:
        verbose_name = "Code Challenge"
        verbose_name_plural = "Code Challenges"

    def __str__(self):
        return f"Challenge ({self.language}): {self.element.title}"


class PauseQuestion(TimestampMixin):
    """A reflective pause-point (no grading, think about it)."""

    element = models.OneToOneField(
        InteractiveElement, on_delete=models.CASCADE, related_name="pause_question"
    )
    question_text = models.TextField()
    suggested_answer = models.TextField(blank=True, help_text="Revealed after user reflects")
    discussion_prompt = models.TextField(blank=True, help_text="Optional follow-up discussion")

    class Meta:
        verbose_name = "Pause Question"
        verbose_name_plural = "Pause Questions"

    def __str__(self):
        return f"Pause: {self.question_text[:60]}"


class UserResponse(TimestampMixin):
    """A student's response to an interactive element."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="responses")
    element = models.ForeignKey(InteractiveElement, on_delete=models.CASCADE, related_name="responses")
    question = models.ForeignKey(
        QuizQuestion, on_delete=models.CASCADE, null=True, blank=True, related_name="responses"
    )
    response_data = models.JSONField(
        help_text="User's answer: quiz option(s), code submission, or reflection text"
    )
    is_correct = models.BooleanField(null=True, blank=True)
    score = models.PositiveIntegerField(default=0)
    attempts = models.PositiveIntegerField(default=1)
    time_spent_seconds = models.PositiveIntegerField(default=0)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-submitted_at"]
        verbose_name = "User Response"
        verbose_name_plural = "User Responses"
        indexes = [
            models.Index(fields=["user", "element"]),
        ]

    def __str__(self):
        status = "✓" if self.is_correct else "✗" if self.is_correct is False else "?"
        return f"{self.user.email} → {self.element.title} [{status}]"
