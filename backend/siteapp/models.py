from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Product(models.Model):
    name = models.CharField("Название", max_length=100)
    category = models.CharField("Категория", max_length=60)
    specs = models.CharField("Характеристики", max_length=120)
    image = models.CharField(
        "Модель",
        max_length=20,
        choices=[
            ("tent", "Палатка"),
            ("pack", "Рюкзак"),
            ("mat", "Коврик"),
            ("bottle", "Термос"),
        ],
    )
    color = models.CharField(
        "Цвет",
        max_length=20,
        choices=[
            ("amber", "Охра"),
            ("pine", "Хвоя"),
            ("blue", "Синий"),
            ("red", "Терракота"),
        ],
    )
    price = models.PositiveIntegerField("Цена, ₽", validators=[MinValueValidator(1)])
    active = models.BooleanField("В продаже", default=True)

    class Meta:
        verbose_name = "товар"
        verbose_name_plural = "товары"
        ordering = ("id",)

    def __str__(self):
        return self.name


class Order(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Новый"
        READY = "ready", "Готов к выдаче"
        DONE = "done", "Выдан"
        CANCEL = "cancel", "Отменён"

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, verbose_name="Покупатель"
    )
    created = models.DateTimeField("Создан", auto_now_add=True)
    items = models.JSONField("Состав заказа")
    total = models.PositiveBigIntegerField("Сумма, ₽")
    status = models.CharField(
        "Статус", max_length=10, choices=Status.choices, default=Status.NEW
    )

    class Meta:
        ordering = ("-created",)
        verbose_name = "заказ"
        verbose_name_plural = "заказы"

    def __str__(self):
        return f"Заказ №{self.pk}"
