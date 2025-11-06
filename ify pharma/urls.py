from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Custom admin panel first (important: before store urls)
    path('adminpanel/', include(('pharma_admin.urls', 'pharma_admin'), namespace='pharma_admin')),

    # Store app
    path('', include('store.urls')),
    ]

# To display images in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
