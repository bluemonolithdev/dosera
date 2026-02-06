"""Course filters for search and discovery."""

import django_filters

from .models import Course


class CourseFilter(django_filters.FilterSet):
    """Filter courses by category, difficulty, price, rating."""

    category = django_filters.CharFilter(field_name="category__slug")
    difficulty = django_filters.ChoiceFilter(choices=Course.Difficulty.choices)
    is_free = django_filters.BooleanFilter()
    min_price = django_filters.NumberFilter(field_name="price", lookup_expr="gte")
    max_price = django_filters.NumberFilter(field_name="price", lookup_expr="lte")
    min_rating = django_filters.NumberFilter(field_name="avg_rating", lookup_expr="gte")
    language = django_filters.CharFilter()
    instructor = django_filters.NumberFilter(field_name="instructor__id")
    tags = django_filters.CharFilter(method="filter_tags")

    class Meta:
        model = Course
        fields = ["category", "difficulty", "is_free", "language", "instructor"]

    def filter_tags(self, queryset, name, value):
        """Filter courses containing a specific tag."""
        return queryset.filter(tags__contains=[value])
