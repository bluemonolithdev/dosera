"""Interactive element views."""

from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from utils.permissions import IsInstructorOrAdmin

from .models import CodeChallenge, InteractiveElement, PauseQuestion, QuizQuestion, UserResponse
from .serializers import (
    CodeChallengeWriteSerializer,
    InteractiveElementSerializer,
    InteractiveElementWriteSerializer,
    PauseQuestionWriteSerializer,
    QuizQuestionDetailSerializer,
    QuizQuestionWriteSerializer,
    SubmitCodeResponseSerializer,
    SubmitPauseResponseSerializer,
    SubmitQuizResponseSerializer,
    UserResponseSerializer,
)


class LessonElementsView(generics.ListCreateAPIView):
    """List interactive elements for a lesson, or create new ones (instructor)."""

    def get_permissions(self):
        if self.request.method == "GET":
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated(), IsInstructorOrAdmin()]

    def get_serializer_class(self):
        if self.request.method == "GET":
            return InteractiveElementSerializer
        return InteractiveElementWriteSerializer

    def get_queryset(self):
        return InteractiveElement.objects.filter(
            lesson_id=self.kwargs["lesson_id"]
        ).prefetch_related("quiz_questions", "code_challenge", "pause_question")


class ElementDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Get/update/delete an interactive element."""

    def get_permissions(self):
        if self.request.method == "GET":
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated(), IsInstructorOrAdmin()]

    def get_serializer_class(self):
        if self.request.method == "GET":
            return InteractiveElementSerializer
        return InteractiveElementWriteSerializer

    def get_queryset(self):
        return InteractiveElement.objects.all().prefetch_related(
            "quiz_questions", "code_challenge", "pause_question"
        )


# ─── Instructor: Manage Questions/Challenges ───────────────────────────


class QuizQuestionListCreateView(generics.ListCreateAPIView):
    """Add quiz questions to an element."""

    serializer_class = QuizQuestionWriteSerializer
    permission_classes = [permissions.IsAuthenticated, IsInstructorOrAdmin]

    def get_queryset(self):
        return QuizQuestion.objects.filter(element_id=self.kwargs["element_id"])


class CodeChallengeCreateView(generics.CreateAPIView):
    """Add a code challenge to an element."""

    serializer_class = CodeChallengeWriteSerializer
    permission_classes = [permissions.IsAuthenticated, IsInstructorOrAdmin]


class PauseQuestionCreateView(generics.CreateAPIView):
    """Add a pause question to an element."""

    serializer_class = PauseQuestionWriteSerializer
    permission_classes = [permissions.IsAuthenticated, IsInstructorOrAdmin]


# ─── Student: Submit Responses ──────────────────────────────────────────


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def submit_quiz_response(request, element_id):
    """Submit an answer to a quiz question."""
    serializer = SubmitQuizResponseSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    try:
        question = QuizQuestion.objects.get(
            id=serializer.validated_data["question_id"],
            element_id=element_id,
        )
    except QuizQuestion.DoesNotExist:
        return Response(
            {"success": False, "message": "Question not found."},
            status=status.HTTP_404_NOT_FOUND,
        )

    answer = serializer.validated_data["answer"]
    correct_answer = question.correct_answer

    # Check correctness
    if isinstance(correct_answer, list):
        is_correct = sorted(answer) == sorted(correct_answer) if isinstance(answer, list) else False
    else:
        is_correct = answer == correct_answer

    # Get or create response (supports multiple attempts)
    existing = UserResponse.objects.filter(
        user=request.user, element_id=element_id, question=question
    ).first()

    if existing:
        existing.response_data = {"answer": answer}
        existing.is_correct = is_correct
        existing.attempts += 1
        existing.score = question.element.points if is_correct else 0
        existing.time_spent_seconds += serializer.validated_data.get("time_spent_seconds", 0)
        existing.save()
        response_obj = existing
    else:
        response_obj = UserResponse.objects.create(
            user=request.user,
            element_id=element_id,
            question=question,
            response_data={"answer": answer},
            is_correct=is_correct,
            score=question.element.points if is_correct else 0,
            time_spent_seconds=serializer.validated_data.get("time_spent_seconds", 0),
        )

    # Return result with explanation
    result = QuizQuestionDetailSerializer(question).data
    result["is_correct"] = is_correct
    result["attempts"] = response_obj.attempts
    result["score"] = response_obj.score

    return Response({"success": True, "result": result})


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def submit_code_response(request, element_id):
    """Submit code for a challenge."""
    serializer = SubmitCodeResponseSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    try:
        element = InteractiveElement.objects.get(id=element_id, element_type="code_challenge")
        challenge = element.code_challenge
    except (InteractiveElement.DoesNotExist, CodeChallenge.DoesNotExist):
        return Response(
            {"success": False, "message": "Challenge not found."},
            status=status.HTTP_404_NOT_FOUND,
        )

    code = serializer.validated_data["code"]

    # In production, this would run in a sandboxed environment (e.g., Judge0 API)
    # For MVP, we do basic string matching against expected outputs
    test_results = []
    all_passed = True
    for tc in challenge.test_cases:
        # Placeholder: in production, execute code against test case
        passed = False  # Will be replaced with actual code execution
        test_results.append({
            "input": tc.get("input", ""),
            "expected": tc.get("expected_output", ""),
            "passed": passed,
            "is_hidden": tc.get("is_hidden", False),
        })
        if not passed:
            all_passed = False

    # Save response
    existing = UserResponse.objects.filter(user=request.user, element=element).first()
    if existing:
        existing.response_data = {"code": code, "language": serializer.validated_data["language"]}
        existing.is_correct = all_passed
        existing.attempts += 1
        existing.score = element.points if all_passed else 0
        existing.time_spent_seconds += serializer.validated_data.get("time_spent_seconds", 0)
        existing.save()
    else:
        UserResponse.objects.create(
            user=request.user,
            element=element,
            response_data={"code": code, "language": serializer.validated_data["language"]},
            is_correct=all_passed,
            score=element.points if all_passed else 0,
            time_spent_seconds=serializer.validated_data.get("time_spent_seconds", 0),
        )

    # Filter hidden test cases from response
    visible_results = [r for r in test_results if not r.get("is_hidden")]

    return Response({
        "success": True,
        "all_passed": all_passed,
        "test_results": visible_results,
        "solution_code": challenge.solution_code if all_passed else None,
    })


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def submit_pause_response(request, element_id):
    """Submit a reflection for a pause question."""
    serializer = SubmitPauseResponseSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    try:
        element = InteractiveElement.objects.get(id=element_id, element_type="pause_question")
        pause = element.pause_question
    except (InteractiveElement.DoesNotExist, PauseQuestion.DoesNotExist):
        return Response(
            {"success": False, "message": "Pause question not found."},
            status=status.HTTP_404_NOT_FOUND,
        )

    UserResponse.objects.update_or_create(
        user=request.user,
        element=element,
        defaults={
            "response_data": {"reflection": serializer.validated_data["reflection"]},
            "is_correct": None,  # Reflections aren't graded
            "score": element.points,  # Full points for reflecting
            "time_spent_seconds": serializer.validated_data.get("time_spent_seconds", 0),
        },
    )

    return Response({
        "success": True,
        "suggested_answer": pause.suggested_answer,
    })


class MyResponsesView(generics.ListAPIView):
    """List the current user's responses for a lesson's elements."""

    serializer_class = UserResponseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return UserResponse.objects.filter(
            user=self.request.user,
            element__lesson_id=self.kwargs["lesson_id"],
        )
