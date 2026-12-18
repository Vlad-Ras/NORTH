from django.contrib import admin

from .models import Order, Product

admin.site.site_header = "NORTH"


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "category",
        "price",
        "active",
    )
    list_editable = (
        "price",
        "active",
    )
    list_filter = (
        "category",
        "active",
    )
    search_fields = ("name",)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "customer",
        "created",
        "total",
        "status",
    )
    list_filter = ("status",)
    readonly_fields = (
        "customer",
        "created",
        "total",
        "items",
    )

    def has_add_permission(self, request):
        return False
