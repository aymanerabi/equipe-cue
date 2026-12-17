from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

admin.site.site_header = "STORE CUE MAROC — Administration"

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("", include("store.urls")),
    # Sert les images uploadées (pour un petit hébergement ; en grosse prod, passer par Nginx)
    re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
]
