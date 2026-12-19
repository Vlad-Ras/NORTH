from copy import copy

from django.core.exceptions import ValidationError as ModelError
from django.utils.timezone import localdate
from rest_framework import serializers

from .models import Booking, Client, Country, Tour


class CountrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = ("id", "name")


class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = ("id", "name", "phone", "email")


class TourSerializer(serializers.ModelSerializer):
    country_name = serializers.CharField(source="country.name", read_only=True)
    available = serializers.SerializerMethodField()

    def get_available(self, obj):
        reserved = (
            obj.reserved_seats if hasattr(obj, "reserved_seats") else obj.reserved()
        )
        return obj.capacity - reserved

    class Meta:
        model = Tour
        fields = (
            "id",
            "country",
            "country_name",
            "title",
            "description",
            "start",
            "end",
            "price",
            "capacity",
            "available",
            "active",
            "gear",
        )

    def validate(self, attrs):
        tour = copy(self.instance) if self.instance else Tour()
        for key in ("start", "end", "capacity"):
            if key in attrs:
                setattr(tour, key, attrs[key])
        try:
            tour.clean()
        except ModelError as exc:
            raise serializers.ValidationError(exc.message_dict) from exc
        return attrs


class BookingSerializer(serializers.ModelSerializer):
    title = serializers.CharField(source="tour.title", read_only=True)
    start = serializers.DateField(source="tour.start", read_only=True)
    can_cancel = serializers.SerializerMethodField()

    def get_can_cancel(self, obj):
        return not obj.cancelled and obj.tour.start > localdate()

    contact = ClientSerializer(write_only=True)
    price = serializers.IntegerField(write_only=True, min_value=1)

    class Meta:
        model = Booking
        fields = (
            "id",
            "tour",
            "title",
            "start",
            "seats",
            "price",
            "total",
            "created",
            "cancelled",
            "can_cancel",
            "contact",
        )
        read_only_fields = ("total", "created", "cancelled")

    def create(self, validated_data):
        try:
            tour = Tour.objects.select_for_update().get(pk=validated_data["tour"].pk)
        except Tour.DoesNotExist as exc:
            raise serializers.ValidationError("Тур удалён. Обновите список туров.") from exc
        seats = validated_data["seats"]
        if not tour.active or tour.start <= localdate():
            raise serializers.ValidationError("Бронирование закрыто.")
        if validated_data["price"] != tour.price:
            raise serializers.ValidationError("Цена изменилась. Обновите страницу.")
        if tour.reserved() + seats > tour.capacity:
            raise serializers.ValidationError("Недостаточно мест. Обновите страницу.")
        user = self.context["request"].user
        if tour.bookings.filter(cancelled=False, client__user=user).exists():
            raise serializers.ValidationError("Вы уже забронировали этот тур.")
        client, _ = Client.objects.update_or_create(
            user=user, defaults=validated_data["contact"]
        )
        return Booking.objects.create(
            client=client, tour=tour, seats=seats, total=seats * tour.price
        )
