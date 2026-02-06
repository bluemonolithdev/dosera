"""Payments admin configuration."""

from django.contrib import admin

from .models import CoursePurchase, Payment, SubscriptionPlan, UserSubscription


@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ["name", "price_monthly", "price_annual", "trial_days", "is_active", "order"]
    list_filter = ["is_active"]
    prepopulated_fields = {"slug": ("name",)}


@admin.register(UserSubscription)
class UserSubscriptionAdmin(admin.ModelAdmin):
    list_display = ["user", "plan", "status", "billing_interval", "current_period_end", "cancel_at_period_end"]
    list_filter = ["status", "billing_interval"]
    raw_id_fields = ["user"]


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ["user", "amount", "currency", "status", "payment_type", "created_at"]
    list_filter = ["status", "payment_type"]
    raw_id_fields = ["user", "course"]


@admin.register(CoursePurchase)
class CoursePurchaseAdmin(admin.ModelAdmin):
    list_display = ["user", "course", "purchased_at"]
    raw_id_fields = ["user", "course", "payment"]
