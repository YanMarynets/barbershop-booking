from django.contrib import admin

from bookings.models import (
    Schedule,
    Booking,
    Service,
)


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "price",
        "duration_minutes",
        "is_active",
    )
    list_filter = ("is_active",)
    search_fields = ("name",)


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ("barber", "weekday", "start_time", "end_time")
    list_filter = ("weekday", "barber")


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        "client",
        "barber",
        "service",
        "start_at",
        "status",
        "created_at",
    )
    list_filter = (
        "status",
        "barber",
        "service",
    )
    search_fields = (
        "client__user__username",
        "client__user__first_name",
        "client__user__last_name",
        "barber__user__username",
        "service__name",
    )
    ordering = ("-start_at",)
    readonly_fields = ("created_at",)
