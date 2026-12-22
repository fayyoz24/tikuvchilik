from django.contrib import admin
from django.urls import path, re_path, include
from django.conf import settings
from django.views.static import serve

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("api.urls")),
    # /media/ ni Django o'zi beradi (DEBUG=0 da ham). PythonAnywhere'da Web > Static files
    # bo'limida /media/ ni sozlasangiz, u shu yo'ldan oldin ushlab oladi va ancha tez ishlaydi.
    re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
]
