
from django.contrib import admin
from django.urls import path, include
from hotel import admin_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('admin/tools/session-manager/', admin_views.admin_session_manager, name='admin_session_manager'),
    path('admin/tools/cookie-manager/', admin_views.admin_cookie_manager, name='admin_cookie_manager'),
    path('admin/tools/session-info/', admin_views.admin_session_info, name='admin_session_info'),
    path('admin/tools/cookie-info/', admin_views.admin_cookie_info, name='admin_cookie_info'),
    path('', include('hotel.urls')),
]
