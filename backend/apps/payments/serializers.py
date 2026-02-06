"""Payment serializers."""

from rest_framework import serializers

from .models import CoursePurchase, Payment, SubscriptionPlan, UserSubscription


class SubscriptionPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubscriptionPlan
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "price_monthly",
            "price_annual",
            "features",
            "max_courses",
            "trial_days",
        ]


class UserSubscriptionSerializer(serializers.ModelSerializer):
    plan_info = SubscriptionPlanSerializer(source="plan", read_only=True)

    class Meta:
        model = UserSubscription
        fields = [
            "id",
            "plan",
            "plan_info",
            "status",
            "billing_interval",
            "current_period_start",
            "current_period_end",
            "cancel_at_period_end",
            "trial_end",
            "is_active_subscription",
        ]
        read_only_fields = fields


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            "id",
            "stripe_payment_intent_id",
            "amount",
            "currency",
            "status",
            "payment_type",
            "course",
            "description",
            "created_at",
        ]
        read_only_fields = fields


class CreateCheckoutSerializer(serializers.Serializer):
    """Create a Stripe checkout session."""

    plan_slug = serializers.CharField(required=False)
    billing_interval = serializers.ChoiceField(choices=["monthly", "annual"], default="monthly")
    course_id = serializers.IntegerField(required=False, help_text="For one-time course purchase")


class CoursePurchaseSerializer(serializers.ModelSerializer):
    course_title = serializers.CharField(source="course.title", read_only=True)

    class Meta:
        model = CoursePurchase
        fields = ["id", "course", "course_title", "purchased_at"]
        read_only_fields = fields
