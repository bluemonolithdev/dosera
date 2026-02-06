"""Payment URLs."""

from django.urls import path

from . import views

urlpatterns = [
    path("plans/", views.SubscriptionPlanListView.as_view(), name="plan-list"),
    path("subscription/", views.MySubscriptionView.as_view(), name="my-subscription"),
    path("checkout/", views.create_checkout_session, name="create-checkout"),
    path("billing-portal/", views.create_billing_portal, name="billing-portal"),
    path("webhook/", views.stripe_webhook, name="stripe-webhook"),
    path("history/", views.PaymentHistoryView.as_view(), name="payment-history"),
    path("purchases/", views.MyPurchasesView.as_view(), name="my-purchases"),
]
