"""Payment views — Stripe integration."""

import logging

import stripe
from django.conf import settings
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from apps.courses.models import Course, Enrollment

from .models import CoursePurchase, Payment, SubscriptionPlan, UserSubscription
from .serializers import (
    CoursePurchaseSerializer,
    CreateCheckoutSerializer,
    PaymentSerializer,
    SubscriptionPlanSerializer,
    UserSubscriptionSerializer,
)

logger = logging.getLogger(__name__)
stripe.api_key = settings.STRIPE_SECRET_KEY


class SubscriptionPlanListView(generics.ListAPIView):
    """List available subscription plans."""

    queryset = SubscriptionPlan.objects.filter(is_active=True)
    serializer_class = SubscriptionPlanSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None


class MySubscriptionView(generics.RetrieveAPIView):
    """Get current user's subscription."""

    serializer_class = UserSubscriptionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        sub, _ = UserSubscription.objects.get_or_create(
            user=self.request.user,
            defaults={"status": "expired"},
        )
        return sub


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def create_checkout_session(request):
    """Create a Stripe Checkout Session for subscription or one-time purchase."""
    serializer = CreateCheckoutSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    user = request.user
    plan_slug = serializer.validated_data.get("plan_slug")
    course_id = serializer.validated_data.get("course_id")
    billing_interval = serializer.validated_data.get("billing_interval", "monthly")

    try:
        # Get or create Stripe customer
        sub, _ = UserSubscription.objects.get_or_create(
            user=user, defaults={"status": "expired"}
        )
        if not sub.stripe_customer_id:
            customer = stripe.Customer.create(
                email=user.email,
                name=user.full_name,
                metadata={"user_id": user.id},
            )
            sub.stripe_customer_id = customer.id
            sub.save(update_fields=["stripe_customer_id"])

        if plan_slug:
            # Subscription checkout
            plan = SubscriptionPlan.objects.get(slug=plan_slug, is_active=True)
            price_id = plan.stripe_annual_price_id if billing_interval == "annual" else plan.stripe_monthly_price_id

            session = stripe.checkout.Session.create(
                customer=sub.stripe_customer_id,
                mode="subscription",
                line_items=[{"price": price_id, "quantity": 1}],
                success_url=f"{settings.FRONTEND_URL}/payment/success?session_id={{CHECKOUT_SESSION_ID}}",
                cancel_url=f"{settings.FRONTEND_URL}/payment/cancel",
                subscription_data={
                    "trial_period_days": plan.trial_days if sub.status != "expired" else 0,
                    "metadata": {"user_id": user.id, "plan_id": plan.id},
                },
                metadata={"user_id": user.id, "type": "subscription"},
            )

        elif course_id:
            # One-time course purchase
            course = Course.objects.get(id=course_id, status="published")
            session = stripe.checkout.Session.create(
                customer=sub.stripe_customer_id,
                mode="payment",
                line_items=[{
                    "price_data": {
                        "currency": "usd",
                        "product_data": {
                            "name": course.title,
                            "description": course.short_description or course.title,
                        },
                        "unit_amount": int(course.price * 100),  # Cents
                    },
                    "quantity": 1,
                }],
                success_url=f"{settings.FRONTEND_URL}/payment/success?session_id={{CHECKOUT_SESSION_ID}}",
                cancel_url=f"{settings.FRONTEND_URL}/payment/cancel",
                metadata={"user_id": user.id, "course_id": course.id, "type": "one_time"},
            )
        else:
            return Response(
                {"success": False, "message": "Provide plan_slug or course_id."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response({
            "success": True,
            "checkout_url": session.url,
            "session_id": session.id,
        })

    except SubscriptionPlan.DoesNotExist:
        return Response({"success": False, "message": "Plan not found."}, status=status.HTTP_404_NOT_FOUND)
    except Course.DoesNotExist:
        return Response({"success": False, "message": "Course not found."}, status=status.HTTP_404_NOT_FOUND)
    except stripe.error.StripeError as e:
        logger.error(f"Stripe error: {e}")
        return Response({"success": False, "message": str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def create_billing_portal(request):
    """Create a Stripe billing portal session for subscription management."""
    try:
        sub = UserSubscription.objects.get(user=request.user)
        if not sub.stripe_customer_id:
            return Response(
                {"success": False, "message": "No billing account found."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        session = stripe.billing_portal.Session.create(
            customer=sub.stripe_customer_id,
            return_url=f"{settings.FRONTEND_URL}/dashboard/billing",
        )
        return Response({"success": True, "portal_url": session.url})

    except UserSubscription.DoesNotExist:
        return Response({"success": False, "message": "No subscription found."}, status=status.HTTP_404_NOT_FOUND)


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def stripe_webhook(request):
    """Handle Stripe webhook events."""
    payload = request.body
    sig_header = request.META.get("HTTP_STRIPE_SIGNATURE", "")

    try:
        event = stripe.Webhook.construct_event(payload, sig_header, settings.STRIPE_WEBHOOK_SECRET)
    except ValueError:
        return Response(status=status.HTTP_400_BAD_REQUEST)
    except stripe.error.SignatureVerificationError:
        return Response(status=status.HTTP_400_BAD_REQUEST)

    event_type = event["type"]
    data = event["data"]["object"]

    logger.info(f"Stripe webhook: {event_type}")

    if event_type == "checkout.session.completed":
        _handle_checkout_completed(data)
    elif event_type == "customer.subscription.updated":
        _handle_subscription_updated(data)
    elif event_type == "customer.subscription.deleted":
        _handle_subscription_deleted(data)
    elif event_type == "invoice.payment_succeeded":
        _handle_payment_succeeded(data)
    elif event_type == "invoice.payment_failed":
        _handle_payment_failed(data)

    return Response({"received": True})


def _handle_checkout_completed(data):
    """Process completed checkout session."""
    metadata = data.get("metadata", {})
    user_id = metadata.get("user_id")

    if not user_id:
        return

    if metadata.get("type") == "one_time":
        # One-time course purchase
        course_id = metadata.get("course_id")
        if course_id:
            try:
                from apps.users.models import User

                user = User.objects.get(id=user_id)
                course = Course.objects.get(id=course_id)

                payment = Payment.objects.create(
                    user=user,
                    stripe_payment_intent_id=data.get("payment_intent"),
                    amount=data.get("amount_total", 0) / 100,
                    currency=data.get("currency", "usd"),
                    status="succeeded",
                    payment_type="one_time",
                    course=course,
                )
                CoursePurchase.objects.get_or_create(user=user, course=course, defaults={"payment": payment})
                Enrollment.objects.get_or_create(
                    user=user, course=course, defaults={"payment_type": "one_time"}
                )
            except Exception as e:
                logger.error(f"Error processing one-time purchase: {e}")


def _handle_subscription_updated(data):
    """Update subscription status from Stripe."""
    stripe_sub_id = data.get("id")
    try:
        sub = UserSubscription.objects.get(stripe_subscription_id=stripe_sub_id)
        sub.status = data.get("status", sub.status)
        sub.current_period_start = data.get("current_period_start")
        sub.current_period_end = data.get("current_period_end")
        sub.cancel_at_period_end = data.get("cancel_at_period_end", False)
        sub.save()
    except UserSubscription.DoesNotExist:
        # New subscription — link it to user
        customer_id = data.get("customer")
        try:
            sub = UserSubscription.objects.get(stripe_customer_id=customer_id)
            sub.stripe_subscription_id = stripe_sub_id
            sub.status = data.get("status", "active")
            sub.current_period_start = data.get("current_period_start")
            sub.current_period_end = data.get("current_period_end")
            sub.save()
        except UserSubscription.DoesNotExist:
            logger.warning(f"No user found for Stripe customer {customer_id}")


def _handle_subscription_deleted(data):
    """Handle subscription cancellation."""
    stripe_sub_id = data.get("id")
    try:
        sub = UserSubscription.objects.get(stripe_subscription_id=stripe_sub_id)
        sub.status = "cancelled"
        sub.save(update_fields=["status"])
    except UserSubscription.DoesNotExist:
        pass


def _handle_payment_succeeded(data):
    """Record successful payment."""
    customer_id = data.get("customer")
    try:
        sub = UserSubscription.objects.get(stripe_customer_id=customer_id)
        Payment.objects.create(
            user=sub.user,
            stripe_payment_intent_id=data.get("payment_intent"),
            amount=data.get("amount_paid", 0) / 100,
            currency=data.get("currency", "usd"),
            status="succeeded",
            payment_type="subscription",
            description=f"Subscription payment - {sub.plan.name if sub.plan else 'Unknown'}",
        )
    except UserSubscription.DoesNotExist:
        pass


def _handle_payment_failed(data):
    """Handle failed payment."""
    customer_id = data.get("customer")
    try:
        sub = UserSubscription.objects.get(stripe_customer_id=customer_id)
        sub.status = "past_due"
        sub.save(update_fields=["status"])
        Payment.objects.create(
            user=sub.user,
            stripe_payment_intent_id=data.get("payment_intent"),
            amount=data.get("amount_due", 0) / 100,
            currency=data.get("currency", "usd"),
            status="failed",
            payment_type="subscription",
        )
    except UserSubscription.DoesNotExist:
        pass


class PaymentHistoryView(generics.ListAPIView):
    """List user's payment history."""

    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Payment.objects.filter(user=self.request.user)


class MyPurchasesView(generics.ListAPIView):
    """List user's one-time course purchases."""

    serializer_class = CoursePurchaseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return CoursePurchase.objects.filter(user=self.request.user).select_related("course")
