from datetime import timedelta

from django.db import migrations
from django.utils.timezone import localdate


def routes(apps, schema_editor):
    Country = apps.get_model("tourism", "Country")
    Tour = apps.get_model("tourism", "Tour")
    Product = apps.get_model("siteapp", "Product")
    routes = [
        (
            "Россия",
            "Ладожские шхеры",
            "Из Сортавалы на байдарках к островам. Две ночи в палатках, радиальный выход к скалам и возвращение по воде.",
            21,
            3,
            17900,
            10,
            ["tent", "mat"],
        ),
        (
            "Грузия",
            "Тропами Сванетии",
            "Пеший маршрут из Местии через горные сёла к Ушгули. Ночуем в гостевых домах, днём идём налегке.",
            45,
            6,
            54900,
            8,
            ["pack", "bottle"],
        ),
        (
            "Казахстан",
            "Кольсайские озёра",
            "Старт из Алматы. Прогулки вдоль берега, переход к среднему озеру и ночёвки в горах.",
            63,
            4,
            37500,
            12,
            ["mat", "pack"],
        ),
        (
            "Россия",
            "Хибины пешком",
            "Кольцевой поход от Кировска через перевалы и долины. Пять ходовых дней с полным рюкзаком.",
            95,
            5,
            28900,
            8,
            ["pack", "tent", "bottle"],
        ),
    ]
    for name, title, description, offset, days, price, capacity, gear in routes:
        country, _ = Country.objects.get_or_create(name=name)
        start = localdate() + timedelta(days=offset)
        tour = Tour.objects.create(
            country=country,
            title=title,
            description=description,
            start=start,
            end=start + timedelta(days=days - 1),
            price=price,
            capacity=capacity,
        )
        for kind in gear:
            item = (
                Product.objects.filter(image=kind, active=True).order_by("pk").first()
            )
            if item:
                tour.gear.add(item)


class Migration(migrations.Migration):
    dependencies = (("tourism", "0001_initial"),)
    operations = (migrations.RunPython(routes),)
