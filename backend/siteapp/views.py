import json

from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import FileResponse, JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods

from .models import Order, Product

DIST = settings.BASE_DIR.parent / "frontend" / "dist"


@require_GET
def index(request):
    return FileResponse((DIST / "index.html").open("rb"), content_type="text/html")


@require_GET
def products(request):
    return JsonResponse(
        {"products": list(Product.objects.filter(active=True).values())}
    )


def order_list(query):
    return JsonResponse(
        {
            "orders": list(
                query.values(
                    "id", "created", "items", "total", "status", "customer__username"
                )
            ),
            "labels": dict(Order.Status.choices),
        }
    )


@never_cache
@require_http_methods(["GET", "POST"])
def orders(request):
    if not request.user.is_authenticated:
        raise PermissionDenied
    if request.method == "GET":
        return order_list(Order.objects.filter(customer=request.user))
    try:
        cart = json.loads(request.POST.get("cart", ""))
    except (ValueError, RecursionError):
        cart = None
    if (
        not isinstance(cart, dict)
        or not 1 <= len(cart) <= 100
        or any(
            not key.isascii()
            or not key.isdigit()
            or key.startswith("0")
            or len(key) > 12
            or type(qty) is not int
            or not 1 <= qty <= 20
            for key, qty in cart.items()
        )
    ):
        return JsonResponse(
            {"error": "Проверьте товары и количество в корзине."}, status=400
        )
    return create_order(request.user, cart, request.POST.get("total"))


@transaction.atomic
def create_order(customer, cart, expected_total):
    items = []
    total = 0
    for product in (
        Product.objects.select_for_update()
        .filter(active=True, pk__in=cart)
        .only("name", "price")
    ):
        qty = cart.get(str(product.pk))
        if qty:
            items.append({"name": product.name, "price": product.price, "qty": qty})
            total += product.price * qty
    if len(items) != len(cart) or str(total) != expected_total:
        return JsonResponse(
            {"error": "Ассортимент или цена изменились. Обновите корзину."}, status=409
        )
    order = Order.objects.create(customer=customer, items=items, total=total)
    return JsonResponse({"id": order.pk}, status=201)


@never_cache
@require_http_methods(["GET", "POST"])
def manage(request):
    if not request.user.is_staff or not request.user.has_perm("siteapp.change_order"):
        raise PermissionDenied
    if request.method == "POST":
        status = request.POST.get("status")
        key = request.POST.get("id", "")
        if (
            status not in Order.Status.values
            or not key.isascii()
            or not key.isdigit()
            or len(key) > 12
        ):
            return JsonResponse({"error": "Проверьте заказ и статус."}, status=400)
        order = get_object_or_404(Order, pk=key)
        order.status = status
        order.save(update_fields=["status"])
    return order_list(Order.objects.all())
