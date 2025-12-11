from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    CustomTokenObtainPairView,
    UserRegistrationView,
    ServiceViewSet,
    TimeSlotViewSet,
    BookingViewSet,
)

# Create router for ViewSets
router = DefaultRouter()
router.register(r'users', UserRegistrationView, basename='user')
router.register(r'services', ServiceViewSet, basename='service')
router.register(r'time-slots', TimeSlotViewSet, basename='timeslot')
router.register(r'bookings', BookingViewSet, basename='booking')

# URL patterns
urlpatterns = [
    # JWT Authentication
    path('auth/token/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # Router URLs
    path('', include(router.urls)),
]
