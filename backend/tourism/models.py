from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.db.models import Sum


class Country(models.Model):
    name = models.CharField("Страна", max_length=80, unique=True)

    class Meta:
        ordering = ("name",)
        verbose_name = "страна"
        verbose_name_plural = "страны"

    def __str__(self):
        return self.name


class Client(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        verbose_name="Аккаунт",
    )
    name = models.CharField("ФИО", max_length=150)
    phone = models.CharField(
        "Телефон",
        max_length=24,
        validators=[RegexValidator(r"^\+?[0-9]{7,15}\Z", "Укажите от 7 до 15 цифр.")],
    )
    email = models.EmailField("Почта")

    class Meta:
        verbose_name = "клиент"
        verbose_name_plural = "клиенты"
        ordering = ("name",)

    def __str__(self):
        return self.name


class Tour(models.Model):
    country = models.ForeignKey(
        Country, on_delete=models.PROTECT, verbose_name="Страна"
    )
    title = models.CharField("Маршрут", max_length=120)
    description = models.TextField("Описание")
    start = models.DateField("Выезд")
    end = models.DateField("Возвращение")
    price = models.PositiveIntegerField(
        "Цена за человека, ₽", validators=[MinValueValidator(1)]
    )
    capacity = models.PositiveSmallIntegerField(
        "Всего мест", validators=[MinValueValidator(1)]
    )
    gear = models.ManyToManyField(
        "siteapp.Product", blank=True, verbose_name="Снаряжение"
    )
    active = models.BooleanField("Опубликован", default=True)

    class Meta:
        verbose_name = "тур"
        verbose_name_plural = "туры"
        ordering = ("start", "pk")

    def __str__(self):
        return f"{self.title} · {self.start:%d.%m.%Y}"

    def reserved(self):
        return self.bookings.filter(cancelled=False).aggregate(n=Sum("seats"))["n"] or 0

    def clean(self):
        if self.start and self.end and self.end < self.start:
            raise ValidationError({"end": "Возвращение раньше выезда."})
        if self.pk and self.capacity and self.capacity < self.reserved():
            raise ValidationError({"capacity": "Уже забронировано больше мест."})


class Booking(models.Model):
    client = models.ForeignKey(Client, on_delete=models.PROTECT, verbose_name="Клиент")
    tour = models.ForeignKey(
        Tour, on_delete=models.PROTECT, related_name="bookings", verbose_name="Тур"
    )
    seats = models.PositiveSmallIntegerField(
        "Участники", validators=[MinValueValidator(1)]
    )
    total = models.PositiveBigIntegerField("Итого, ₽")
    created = models.DateTimeField("Создано", auto_now_add=True)
    cancelled = models.BooleanField("Отменено", default=False)

    class Meta:
        verbose_name = "бронирование"
        verbose_name_plural = "бронирования"
        ordering = ("-created",)
        constraints = (
            models.UniqueConstraint(
                fields=["client", "tour"],
                condition=models.Q(cancelled=False),
                name="one_active_booking",
            ),
        )

    def __str__(self):
        return f"№{self.pk} · {self.tour}"
