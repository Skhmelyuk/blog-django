from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls), 
    path("accounts/", include("accounts.urls", namespace="accounts")),
    path('comments/', include('comments.urls', namespace='comments')),
    path("", include("main.urls", namespace="main"))
]


if settings.DEBUG: 
  urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
  urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
  urlpatterns += [path("__reload__/", include("django_browser_reload.urls"))]