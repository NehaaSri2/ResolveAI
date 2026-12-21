
from django.contrib import admin
from .models import SupportTicket


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "employee",
        "category",
        "priority",
        "status",
        "created_at",
    )

    list_filter = ("category", "priority", "status")
    search_fields = ("title", "description", "employee__username")
    ordering = ("-created_at",)
