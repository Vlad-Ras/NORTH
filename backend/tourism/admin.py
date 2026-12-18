from django.contrib import admin

from .models import Booking, Client, Country, Tour

admin.site.register(Country)


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "email", "user")
    search_fields = ("name", "email", "phone")
    readonly_fields = ("user",)


@admin.register(Tour)
class TourAdmin(admin.ModelAdmin):
    list_display = ("title", "country", "start", "end", "price", "capacity", "active")
    list_filter = ("country", "active")
    search_fields = ("title",)
    filter_horizontal = ("gear",)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("id", "tour", "client", "seats", "total", "cancelled")
    list_filter = ("cancelled", "tour")
    readonly_fields = ("client", "tour", "seats", "total", "created")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def get_readonly_fields(self, request, obj=None):
        if obj and obj.cancelled:
            return (*self.readonly_fields, "cancelled")
        return self.readonly_fields
