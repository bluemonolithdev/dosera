"""Custom allauth adapters for Dosera."""

from allauth.account.adapter import DefaultAccountAdapter
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.conf import settings


class CustomAccountAdapter(DefaultAccountAdapter):
    """Customize account registration behavior."""

    def save_user(self, request, user, form, commit=True):
        user = super().save_user(request, user, form, commit=False)
        data = form.cleaned_data
        user.first_name = data.get("first_name", "")
        user.last_name = data.get("last_name", "")
        user.role = data.get("role", "student")
        if commit:
            user.save()
        return user

    def get_email_confirmation_url(self, request, emailconfirmation):
        """Return frontend URL for email confirmation."""
        return f"{settings.FRONTEND_URL}/verify-email/{emailconfirmation.key}"


class CustomSocialAccountAdapter(DefaultSocialAccountAdapter):
    """Customize social login behavior."""

    def save_user(self, request, sociallogin, form=None):
        user = super().save_user(request, sociallogin, form)
        # Pull avatar from social provider
        if sociallogin.account.provider == "google":
            extra = sociallogin.account.extra_data
            if picture := extra.get("picture"):
                user.avatar = picture
                user.save(update_fields=["avatar"])
        return user
