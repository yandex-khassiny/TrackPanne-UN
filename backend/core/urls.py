"""Configuration des URLs principales du projet TrackPanne UN."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/utilisateurs/', include('utilisateurs.urls')),
    path('api/structure/', include('structure.urls')),
    path('api/signalements/', include('signalements.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
