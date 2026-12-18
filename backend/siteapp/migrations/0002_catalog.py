from django.db import migrations


def catalog(apps, schema_editor):
    Product = apps.get_model("siteapp", "Product")
    rows = (
        (
            "Палатка Ладога 2",
            "Палатки",
            "2 места · 2,3 кг · 3 сезона",
            "tent",
            "amber",
            14900,
        ),
        ("Рюкзак Тайга 45", "Рюкзаки", "45 л · 1,4 кг · 62 см", "pack", "pine", 8790),
        ("Термос Кивач", "Термосы", "750 мл · 420 г · Сталь", "bottle", "red", 2390),
        ("Коврик Волна", "Коврики", "185 × 55 см · 480 г", "mat", "blue", 3190),
        ("Рюкзак Валаам 28", "Рюкзаки", "28 л · 820 г · 48 см", "pack", "red", 5490),
        (
            "Палатка Онега 3",
            "Палатки",
            "3 места · 3,1 кг · 3 сезона",
            "tent",
            "pine",
            18600,
        ),
        ("Коврик Сосна", "Коврики", "195 × 65 см · 620 г", "mat", "amber", 3950),
        ("Термос Сегозеро", "Термосы", "1 л · 540 г · Сталь", "bottle", "blue", 2890),
    )
    Product.objects.bulk_create(
        [
            Product(name=n, category=c, specs=s, image=i, color=color, price=p)
            for n, c, s, i, color, p in rows
        ]
    )


class Migration(migrations.Migration):
    dependencies = (("siteapp", "0001_initial"),)
    operations = (migrations.RunPython(catalog, migrations.RunPython.noop),)
