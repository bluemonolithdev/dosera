"""Certificate admin configuration."""

from django.contrib import admin

from .models import Certificate


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ["user", "course", "certificate_number", "issued_at", "is_valid"]
    list_filter = ["is_valid"]
    search_fields = ["user__email", "course__title", "certificate_number"]
    raw_id_fields = ["user", "course"]
    readonly_fields = ["certificate_number"]
