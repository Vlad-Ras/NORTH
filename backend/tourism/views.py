from django.db import transaction
from django.db.models import Q, Sum
from django.db.models.deletion import ProtectedError
from django.utils.timezone import localdate
from rest_framework import mixins, permissions, serializers, viewsets
from rest_framework.authentication import SessionAuthentication
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Booking, Client, Country, Tour
from .serializers import (
    BookingSerializer,
    ClientSerializer,
    CountrySerializer,
    TourSerializer,
)


class Access(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS and view.basename != "client":
            return True
        verb = {
            "POST": "add",
            "PUT": "change",
            "PATCH": "change",
            "DELETE": "delete",
        }.get(request.method, "view")
        return request.user.is_staff and request.user.has_perm(
            f"tourism.{verb}_{view.basename}"
        )


class Directory(viewsets.ModelViewSet):
    authentication_classes = (SessionAuthentication,)
    permission_classes = (Access,)

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError as exc:
            raise serializers.ValidationError(
                "Запись используется в турах или бронированиях."
            ) from exc


class CountryViewSet(Directory):
    queryset = Country.objects.all()
    serializer_class = CountrySerializer


class ClientViewSet(Directory):
    queryset = Client.objects.all()
    serializer_class = ClientSerializer


class Filters(serializers.Serializer):
    country = serializers.IntegerField(
        min_value=1, max_value=2147483647, required=False
    )
    max_price = serializers.IntegerField(
        min_value=1, max_value=2147483647, required=False
    )
    after = serializers.DateField(required=False)
    before = serializers.DateField(required=False)

    def validate(self, attrs):
        if "after" in attrs and "before" in attrs and attrs["after"] > attrs["before"]:
            raise serializers.ValidationError(
                "Дата возвращения раньше выезда. Проверьте даты."
            )
        return attrs


class TourViewSet(Directory):
    serializer_class = TourSerializer
    queryset = (
        Tour.objects.select_related("country")
        .prefetch_related("gear")
        .annotate(
            reserved_seats=Sum(
                "bookings__seats", filter=Q(bookings__cancelled=False), default=0
            )
        )
    )

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if self.request.query_params.get("public") == "1" or not (
            user.is_staff and user.has_perm("tourism.view_tour")
        ):
            qs = qs.filter(active=True, start__gt=localdate())
        if self.action != "list":
            return qs
        filters = Filters(data=self.request.query_params)
        filters.is_valid(raise_exception=True)
        lookups = {
            "country": "country_id",
            "max_price": "price__lte",
            "after": "start__gte",
            "before": "end__lte",
        }
        return qs.filter(
            **{lookups[k]: v for k, v in filters.validated_data.items()}
        ).order_by("start", "pk")

    @transaction.atomic
    def update(self, *args, **kwargs):
        return super().update(*args, **kwargs)


class BookingViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    permission_classes = (permissions.IsAuthenticated,)
    authentication_classes = (SessionAuthentication,)
    serializer_class = BookingSerializer

    def get_queryset(self):
        return Booking.objects.select_related("tour").filter(
            client__user=self.request.user
        )

    @transaction.atomic
    def create(self, *args, **kwargs):
        return super().create(*args, **kwargs)

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def cancel(self, request, pk=None):
        booking = self.get_object()
        if booking.tour.start <= localdate():
            raise serializers.ValidationError("Выезд уже состоялся.")
        booking.cancelled = True
        booking.save(update_fields=["cancelled"])
        return Response(self.get_serializer(booking).data)
