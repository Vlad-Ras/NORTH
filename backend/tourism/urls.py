from rest_framework.routers import DefaultRouter

from .views import BookingViewSet, ClientViewSet, CountryViewSet, TourViewSet

router = DefaultRouter()
router.register("countries", CountryViewSet)
router.register("clients", ClientViewSet)
router.register("tours", TourViewSet)
router.register("bookings", BookingViewSet, basename="booking")
urlpatterns = router.urls
