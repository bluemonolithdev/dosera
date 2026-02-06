"""User views."""

from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from utils.permissions import IsInstructor

from .models import InstructorProfile, User, UserProfile
from .serializers import (
    ChangePasswordSerializer,
    InstructorProfileSerializer,
    InstructorUpdateSerializer,
    UserSerializer,
    UserUpdateSerializer,
)


class MeView(generics.RetrieveUpdateAPIView):
    """Get or update the current user's profile."""

    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return UserUpdateSerializer
        return UserSerializer

    def get_object(self):
        return self.request.user


class UserDetailView(generics.RetrieveAPIView):
    """Public view of a user profile."""

    queryset = User.objects.select_related("profile", "instructor_profile")
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "id"


class InstructorProfileView(generics.RetrieveUpdateAPIView):
    """Get or update instructor profile."""

    permission_classes = [permissions.IsAuthenticated, IsInstructor]

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return InstructorUpdateSerializer
        return InstructorProfileSerializer

    def get_object(self):
        profile, _ = InstructorProfile.objects.get_or_create(user=self.request.user)
        return profile


class InstructorListView(generics.ListAPIView):
    """List all verified instructors."""

    serializer_class = InstructorProfileSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return InstructorProfile.objects.filter(is_verified=True).select_related("user")


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def change_password(request):
    """Change password for the current user."""
    serializer = ChangePasswordSerializer(data=request.data, context={"request": request})
    serializer.is_valid(raise_exception=True)
    request.user.set_password(serializer.validated_data["new_password"])
    request.user.save()
    return Response({"success": True, "message": "Password updated."}, status=status.HTTP_200_OK)
