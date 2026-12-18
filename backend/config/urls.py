from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from django.views.static import serve
from siteapp import accounts, views

urlpatterns = [
    path("api/tourism/", include("tourism.urls")),
    path("admin/", admin.site.urls),
    path("static/<path:path>", serve, {"document_root": settings.STATIC_ROOT}),
    path("assets/<str:path>", serve, {"document_root": views.DIST / "assets"}),
    path("api/session/", accounts.session),
    path("api/register/", accounts.authenticate_user, {"signup": True}),
    path("api/login/", accounts.authenticate_user),
    path("api/logout/", accounts.sign_out),
    path("api/products/", views.products),
    path("api/orders/", views.orders),
    path("api/manage/", views.manage),
    *[
        path(page, views.index)
        for page in (
            "",
            "login/",
            "register/",
            "cart/",
            "profile/",
            "manage/",
            "tours/",
        )
    ],
]
