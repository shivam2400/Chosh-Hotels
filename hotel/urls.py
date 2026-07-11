
from django.urls import path,include
from django.contrib.auth import views as auth_views
from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from . import views
from . import admin_dashboard
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r'hotels', views.HotelViewSet, basename='api-hotels')
router.register(r'rooms', views.RoomViewSet, basename='api-rooms')
router.register(r'bookings', views.BookingViewSet, basename='api-bookings')

urlpatterns = [
    path('', views.home, name='home'),
    path('hotels/', views.hotel_list, name='hotel_list'),
    path('hotel/<int:hotel_id>/', views.hotel_detail, name='hotel_detail'),
    path('register/', views.register_view, name='register'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('book-room/<int:room_id>/', views.book_room, name='book_room'),
    path('booking-confirmation/<int:booking_id>/', views.booking_confirmation, name='booking_confirmation'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('admin-dashboard/', admin_dashboard.admin_dashboard, name='admin_dashboard'),
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    # Pages
    path('cookie', views.cookie_page, name='cookie_page'),
    path('cookie/', views.cookie_page),
    path('session', views.session_page, name='session_page'),
    path('session/', views.session_page),
    # Advanced managers
    path('session-manager/', views.session_manager, name='session_manager'),
    path('cookie-manager/', views.cookie_manager, name='cookie_manager'),
    # Convenience shortcuts
    path('cookie', views.get_demo_cookie, name='cookie_short'),
    path('cookie/', views.get_demo_cookie),
    # Cookie utilities
    path('utils/cookie/set/', views.set_demo_cookie, name='set_demo_cookie'),
    path('utils/cookie/get/', views.get_demo_cookie, name='get_demo_cookie'),
    path('utils/cookie/delete/', views.delete_demo_cookie, name='delete_demo_cookie'),
    # Session utilities
    path('utils/session/set/', views.set_demo_session, name='set_demo_session'),
    path('utils/session/get/', views.get_demo_session, name='get_demo_session'),
    path('utils/session/delete/', views.delete_demo_session, name='delete_demo_session'),
   
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
