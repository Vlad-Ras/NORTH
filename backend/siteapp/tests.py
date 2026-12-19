import json

from django.contrib.auth.models import User
from django.test import Client, TestCase

from .models import Order, Product


class OrderTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.customer = User.objects.create_user("buyer")
        cls.product = Product.objects.first()

    def setUp(self):
        self.client.force_login(self.customer)
        self.data = {
            "cart": json.dumps({self.product.id: 2}),
            "total": self.product.price * 2,
        }

    def test_guest(self):
        self.client.logout()
        self.assertEqual(self.client.post("/api/orders/", self.data).status_code, 403)
        self.assertEqual(self.client.get("/api/manage/").status_code, 403)

    def test_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.customer)
        self.assertEqual(client.post("/api/orders/", self.data).status_code, 403)

    def test_invalid_quantity(self):
        for qty in [0, -1, 21, True, "3", 1.5]:
            self.data["cart"] = json.dumps({self.product.id: qty})
            self.assertEqual(
                self.client.post("/api/orders/", self.data).status_code, 400
            )
        self.assertFalse(Order.objects.exists())

    def test_changed_price(self):
        self.data["total"] = 1
        self.assertEqual(self.client.post("/api/orders/", self.data).status_code, 409)
        self.assertFalse(Order.objects.exists())

    def test_unavailable(self):
        self.product.active = False
        self.product.save()
        self.assertEqual(self.client.post("/api/orders/", self.data).status_code, 409)

    def test_order_history(self):
        self.assertEqual(self.client.post("/api/orders/", self.data).status_code, 201)
        Product.objects.all().delete()
        row = self.client.get("/api/orders/").json()["orders"][0]
        self.assertEqual(row["total"], self.data["total"])
        self.assertEqual(row["items"][0]["name"], self.product.name)
        self.client.force_login(User.objects.create_user("other"))
        self.assertEqual(self.client.get("/api/orders/").json()["orders"], [])

    def test_management(self):
        key = self.client.post("/api/orders/", self.data).json()["id"]
        update = {"id": key, "status": "ready"}
        self.assertEqual(self.client.post("/api/manage/", update).status_code, 403)
        self.client.force_login(User.objects.create_user("staff", is_staff=True))
        self.assertEqual(self.client.get("/api/manage/").status_code, 403)
        self.client.force_login(User.objects.create_superuser("manager"))
        self.assertEqual(
            self.client.post(
                "/api/manage/", {"id": key, "status": "invalid"}
            ).status_code,
            400,
        )
        self.assertEqual(self.client.post("/api/manage/", update).status_code, 200)
        self.assertEqual(Order.objects.get(pk=key).status, "ready")

    def test_invalid_product_ids(self):
        for key in ("0", f"0{self.product.pk}", "1" * 13):
            with self.subTest(key=key):
                self.data["cart"] = json.dumps({key: 2})
                self.assertEqual(self.client.post("/api/orders/", self.data).status_code, 400)
        self.assertFalse(Order.objects.exists())

    def test_order_keeps_original_price(self):
        self.assertEqual(self.client.post("/api/orders/", self.data).status_code, 201)
        price = self.product.price
        Product.objects.filter(pk=self.product.pk).update(price=price + 100)
        order = self.client.get("/api/orders/").json()["orders"][0]
        self.assertEqual(order["items"][0]["price"], price)
        self.assertEqual(order["total"], price * 2)
