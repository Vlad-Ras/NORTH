from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Booking, Client, Tour

base = "/api/tourism/"


class TourismTests(TestCase):
    def setUp(self):
        self.api = APIClient()
        self.user = User.objects.create_user("hiker")
        self.other = User.objects.create_user("traveler")
        self.admin = User.objects.create_superuser("operator")
        self.tour = Tour.objects.first()
        self.contact = {
            "name": "Иван Петров",
            "email": "tour@example.org",
            "phone": "+79000000000",
        }
        self.payload = {
            "tour": self.tour.pk,
            "seats": 2,
            "price": self.tour.price,
            "contact": self.contact,
        }
        self.api.force_login(self.user)

    def book(self, **changes):
        return self.api.post(base + "bookings/", self.payload | changes, format="json")

    def test_filter_date_order(self):
        response = self.api.get(
            base + "tours/", {"after": "2030-07-12", "before": "2030-07-01"}
        )
        self.assertEqual(response.status_code, 400)

    def test_updated_capacity(self):
        self.book()
        self.api.force_login(self.admin)
        url = base + f"tours/{self.tour.pk}/"
        result = self.api.patch(url, {"capacity": 5})
        self.assertEqual(result.json()["available"], 3)
        self.assertEqual(self.api.get(url).json()["available"], 3)

    def test_guest_catalog(self):
        self.api.logout()
        r = self.api.get(
            base + "tours/",
            {
                "country": self.tour.country_id,
                "max_price": self.tour.price,
                "after": self.tour.start,
                "before": self.tour.end,
            },
        )
        self.assertEqual([x["id"] for x in r.json()], [self.tour.id])
        self.assertTrue(r.json()[0]["gear"])
        self.assertEqual(self.api.get(base + "tours/?after=bad").status_code, 400)
        self.assertEqual(self.book().status_code, 403)
        self.assertEqual(self.api.get(base + "clients/").status_code, 403)

    def test_private_data(self):
        row = self.book().json()
        self.api.force_login(self.other)
        self.assertEqual(self.api.get(base + "bookings/").json(), [])
        path = base + f"bookings/{row['id']}/"
        self.assertEqual(self.api.get(path).status_code, 404)
        self.assertEqual(self.api.post(path + "cancel/").status_code, 404)
        self.assertEqual(self.api.get(base + "clients/").status_code, 403)
        self.assertEqual(
            self.api.post(base + "countries/", {"name": "Норвегия"}).status_code, 403
        )

    def test_last_seat(self):
        self.tour.capacity = 1
        self.tour.save()
        self.assertEqual(self.book().status_code, 400)
        booking = self.book(seats=1).json()
        self.api.force_login(self.other)
        self.assertEqual(self.book(seats=1).status_code, 400)
        self.api.force_login(self.user)
        self.assertEqual(
            self.api.post(base + f"bookings/{booking['id']}/cancel/").status_code, 200
        )
        self.api.force_login(self.other)
        self.assertEqual(self.book(seats=1).status_code, 201)

    def test_validation(self):
        for data in [{"price": 1}, {"seats": 0}, {"contact": {}}, {"seats": 999}]:
            self.assertEqual(self.book(**data).status_code, 400)
        self.assertFalse(Client.objects.exists())
        self.tour.active = False
        self.tour.save()
        self.assertEqual(self.book().status_code, 400)
        self.assertEqual(self.api.get(base + f"tours/{self.tour.id}/").status_code, 404)

    def test_total_and_duplicate(self):
        result = self.book(total=1)
        self.assertEqual(result.status_code, 201)
        self.assertEqual(result.json()["total"], self.tour.price * 2)
        self.assertEqual(self.book().status_code, 400)
        self.assertEqual(Booking.objects.count(), 1)
        self.api.force_login(self.admin)
        self.assertEqual(
            self.api.patch(
                base + f"tours/{self.tour.pk}/", {"capacity": 1}
            ).status_code,
            400,
        )
        self.assertEqual(
            self.api.delete(base + f"tours/{self.tour.pk}/").status_code, 400
        )

    def test_crud(self):
        self.api.force_login(self.admin)
        for resource, data in [
            ("countries", {"name": "Норвегия"}),
            ("clients", self.contact),
            (
                "tours",
                {
                    "title": "Вдоль реки",
                    "country": self.tour.country_id,
                    "description": "Сплав",
                    "start": str(self.tour.start),
                    "end": str(self.tour.end),
                    "price": 25000,
                    "capacity": 8,
                },
            ),
        ]:
            url = base + resource + "/"
            result = self.api.post(url, data, format="json")
            self.assertEqual(result.status_code, 201, result.content)
            path = url + str(result.json()["id"]) + "/"
            self.assertEqual(self.api.get(path).status_code, 200)
            field = "title" if resource == "tours" else "name"
            self.assertEqual(
                self.api.patch(path, {field: "Новое название"}).json()[field],
                "Новое название",
            )
            self.assertEqual(self.api.delete(path).status_code, 204)
            self.assertEqual(self.api.get(path).status_code, 404)

    def test_csrf(self):
        self.api = APIClient(enforce_csrf_checks=True)
        self.api.force_login(self.user)
        self.assertEqual(self.book().status_code, 403)

    def test_tour_removed_after_validation(self):
        from rest_framework.exceptions import ValidationError

        from .serializers import BookingSerializer

        serializer = BookingSerializer(data=self.payload)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        Tour.objects.filter(pk=self.tour.pk).delete()
        with self.assertRaisesMessage(ValidationError, "Тур удалён"):
            serializer.save()
        self.assertFalse(Booking.objects.exists())
