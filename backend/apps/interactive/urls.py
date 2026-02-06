"""Interactive element URLs."""

from django.urls import path

from . import views

urlpatterns = [
    # Elements for a lesson
    path("lessons/<int:lesson_id>/elements/", views.LessonElementsView.as_view(), name="lesson-elements"),
    path("lessons/<int:lesson_id>/my-responses/", views.MyResponsesView.as_view(), name="my-responses"),
    # Element CRUD
    path("elements/<int:pk>/", views.ElementDetailView.as_view(), name="element-detail"),
    # Instructor: manage sub-content
    path("elements/<int:element_id>/questions/", views.QuizQuestionListCreateView.as_view(), name="quiz-questions"),
    path("challenges/", views.CodeChallengeCreateView.as_view(), name="create-challenge"),
    path("pause-questions/", views.PauseQuestionCreateView.as_view(), name="create-pause"),
    # Student: submit responses
    path("elements/<int:element_id>/submit/quiz/", views.submit_quiz_response, name="submit-quiz"),
    path("elements/<int:element_id>/submit/code/", views.submit_code_response, name="submit-code"),
    path("elements/<int:element_id>/submit/pause/", views.submit_pause_response, name="submit-pause"),
]
