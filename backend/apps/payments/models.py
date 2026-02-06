"""Payment and subscription models."""

from django.conf import settings
from django.db import models

from utils.mixins import TimestampMixin


class SubscriptionPlan(TimestampMixin):
    """Available subscription plans."""

    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    price_monthly = models.DecimalField(max_digits=10, decimal_places=2)
    price_annual = models.DecimalField(max_digits=10, decimal_places=2)
    stripe_monthly_price_id = models.CharField(max_length=100, blank=True)
    stripe_annual_price_id = models.CharField(max_length=100, blank=True)
    features = models.JSONField(default=list, help_text='["Feature 1", "Feature 2"]')
    max_courses = models.IntegerField(default=-1, help_text="-1 = unlimited")
    is_active = models.BooleanField(default=True)
    trial_days = models.PositiveIntegerField(default=7)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        verbose_name = "Subscription Plan"
        verbose_name_plural = "Subscription Plans"

    def __str__(self):
        return f"{self.name} (${self.price_monthly}/mo)"


class UserSubscription(TimestampMixin):
    """A user's active subscription."""

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        CANCELLED = "cancelled", "Cancelled"
        PAST_DUE = "past_due", "Past Due"
        TRIALING = "trialing", "Trialing"
        EXPIRED = "expired", "Expired"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="subscription")
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.SET_NULL, null=True, related_name="subscriptions")
    stripe_subscription_id = models.CharField(max_length=100, unique=True, blank=True, null=True)
    stripe_customer_id = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.TRIALING)
    billing_interval = models.CharField(
        max_length=10,
        choices=[("monthly", "Monthly"), ("annual", "Annual")],
        default="monthly",
    )
    current_period_start = models.DateTimeField(null=True, blank=True)
    current_period_end = models.DateTimeField(null=True, blank=True)
    cancel_at_period_end = models.BooleanField(default=False)
    trial_end = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "User Subscription"
        verbose_name_plural = "User Subscriptions"

    def __str__(self):
        return f"{self.user.email} → {self.plan.name if self.plan else 'None'} ({self.status})"

    @property
    def is_active_subscription(self):
        return self.status in (self.Status.ACTIVE, self.Status.TRIALING)


class Payment(TimestampMixin):
    """Individual payment records."""

    class PaymentType(models.TextChoices):
        SUBSCRIPTION = "subscription", "Subscription"
        ONE_TIME = "one_time", "One-Time Purchase"
        REFUND = "refund", "Refund"

    class PaymentStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        SUCCEEDED = "succeeded", "Succeeded"
        FAILED = "failed", "Failed"
        REFUNDED = "refunded", "Refunded"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="payments")
    stripe_payment_intent_id = models.CharField(max_length=100, blank=True, unique=True, null=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default="usd")
    status = models.CharField(max_length=20, choices=PaymentStatus.choices, default=PaymentStatus.PENDING)
    payment_type = models.CharField(max_length=20, choices=PaymentType.choices)
    course = models.ForeignKey(
        "courses.Course", on_delete=models.SET_NULL, null=True, blank=True, related_name="payments"
    )
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Payment"
        verbose_name_plural = "Payments"

    def __str__(self):
        return f"{self.user.email}: ${self.amount} ({self.status})"


class CoursePurchase(models.Model):
    """Track one-time course purchases."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="purchases")
    course = models.ForeignKey("courses.Course", on_delete=models.CASCADE, related_name="purchases")
    payment = models.ForeignKey(Payment, on_delete=models.SET_NULL, null=True, related_name="course_purchases")
    purchased_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ["user", "course"]
        ordering = ["-purchased_at"]
        verbose_name = "Course Purchase"
        verbose_name_plural = "Course Purchases"

    def __str__(self):
        return f"{self.user.email} purchased {self.course.title}"
