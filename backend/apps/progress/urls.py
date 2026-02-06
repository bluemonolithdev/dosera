"""Progress tracking URLs."""

from django.urls import path

from . import views

urlpatterns = [
    # Dashboard stats
    path("stats/", views.learning_stats, name="learning-stats"),
    path("streak/", views.StreakView.as_view(), name="streak"),
    path("achievements/", views.UserAchievementsView.as_view(), name="achievements"),
    # Course progress
    path("courses/", views.CourseProgressListView.as_view(), name="course-progress-list"),
    path("courses/<int:course_id>/", views.CourseProgressDetailView.as_view(), name="course-progress-detail"),
    path("courses/<int:course_id>/lessons/", views.LessonProgressListView.as_view(), name="lesson-progress-list"),
    # Video position update
    path("watch/", views.update_watch_position, name="update-watch-position"),
    path("lessons/<int:lesson_id>/complete/", views.mark_lesson_complete, name="mark-lesson-complete"),
]
