from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework.exceptions import PermissionDenied
from django.contrib.auth import get_user_model
from django.db.models import Q

from .models import Service, TimeSlot, Booking
from .serializers import (
    CustomTokenObtainPairSerializer,
    UserRegistrationSerializer,
    UserDetailSerializer,
    ChangePasswordSerializer,
    ServiceSerializer,
    TimeSlotSerializer,
    BookingSerializer,
)
from .permissions import (
    IsServiceOwnerOrAdmin,
    IsSlotOwnerOrAdmin,
    IsBookingOwnerOrAdmin,
    IsStaffOrAdmin,
)

User = get_user_model()


class CustomTokenObtainPairView(TokenObtainPairView):
    """Custom login view that returns user info along with tokens"""
    serializer_class = CustomTokenObtainPairSerializer


class UserRegistrationView(viewsets.ModelViewSet):
    """View for user registration"""
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]
    
    def get_queryset(self):
        if self.request.user.is_authenticated:
            return User.objects.filter(id=self.request.user.id)
        return User.objects.none()
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def register(self, request):
        """User registration endpoint"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def profile(self, request):
        """Get current user profile"""
        serializer = UserDetailSerializer(request.user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['put'], permission_classes=[permissions.IsAuthenticated])
    def update_profile(self, request):
        """Update current user profile"""
        serializer = UserDetailSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def change_password(self, request):
        """Change user password"""
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        user = request.user
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        return Response({'detail': 'Password changed successfully'})
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def logout(self, request):
        """Logout user (client should discard tokens)"""
        # Token blacklist would be implemented here with token_blacklist app
        return Response({'detail': 'Logged out successfully'})


class ServiceViewSet(viewsets.ModelViewSet):
    """ViewSet for Service management"""
    queryset = Service.objects.all()
    serializer_class = ServiceSerializer
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.AllowAny]
        elif self.action in ['create']:
            permission_classes = [permissions.IsAuthenticated, IsStaffOrAdmin]
        elif self.action in ['update', 'partial_update', 'destroy']:
            permission_classes = [permissions.IsAuthenticated, IsServiceOwnerOrAdmin]
        else:
            permission_classes = [permissions.IsAuthenticated]
        return [permission() for permission in permission_classes]
    
    def create(self, request, *args, **kwargs):
        """Create a new service (staff/admin only)"""
        if request.user.role not in ['staff', 'admin']:
            raise PermissionDenied('Only staff and admin can create services')
        return super().create(request, *args, **kwargs)
    
    @action(detail=True, methods=['get'])
    def slots(self, request, pk=None):
        """Get all time slots for a service"""
        service = self.get_object()
        slots = service.slots.all()
        serializer = TimeSlotSerializer(slots, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def my_services(self, request):
        """Get services owned by current user"""
        services = Service.objects.filter(owner=request.user)
        serializer = self.get_serializer(services, many=True)
        return Response(serializer.data)


class TimeSlotViewSet(viewsets.ModelViewSet):
    """ViewSet for TimeSlot management"""
    queryset = TimeSlot.objects.all()
    serializer_class = TimeSlotSerializer
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.AllowAny]
        elif self.action in ['create']:
            permission_classes = [permissions.IsAuthenticated, IsStaffOrAdmin]
        elif self.action in ['update', 'partial_update', 'destroy']:
            permission_classes = [permissions.IsAuthenticated, IsSlotOwnerOrAdmin]
        else:
            permission_classes = [permissions.IsAuthenticated]
        return [permission() for permission in permission_classes]
    
    def get_queryset(self):
        """Filter time slots by service if provided"""
        queryset = TimeSlot.objects.all()
        service_id = self.request.query_params.get('service_id', None)
        if service_id:
            queryset = queryset.filter(service_id=service_id)
        return queryset.order_by('date', 'start_time')
    
    def create(self, request, *args, **kwargs):
        """Create a new time slot (staff/admin only)"""
        if request.user.role not in ['staff', 'admin']:
            raise PermissionDenied('Only staff and admin can create time slots')
        return super().create(request, *args, **kwargs)
    
    @action(detail=False, methods=['get'])
    def available(self, request):
        """Get all available time slots"""
        slots = TimeSlot.objects.filter(status='free').order_by('date', 'start_time')
        serializer = self.get_serializer(slots, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel a time slot"""
        slot = self.get_object()
        if slot.service.owner != request.user and request.user.role != 'admin':
            raise PermissionDenied('You cannot cancel this slot')
        
        slot.status = 'cancelled'
        slot.save()
        serializer = self.get_serializer(slot)
        return Response(serializer.data)


class BookingViewSet(viewsets.ModelViewSet):
    """ViewSet for Booking management"""
    queryset = Booking.objects.all()
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_permissions(self):
        if self.action in ['create']:
            permission_classes = [permissions.IsAuthenticated]
        elif self.action in ['list', 'retrieve']:
            permission_classes = [permissions.IsAuthenticated, IsBookingOwnerOrAdmin]
        elif self.action in ['cancel']:
            permission_classes = [permissions.IsAuthenticated]
        else:
            permission_classes = [permissions.IsAuthenticated]
        return [permission() for permission in permission_classes]
    
    def get_queryset(self):
        """Return bookings for current user or all if admin"""
        if self.request.user.role == 'admin':
            return Booking.objects.all()
        return Booking.objects.filter(user=self.request.user)
    
    def create(self, request, *args, **kwargs):
        """Create a new booking"""
        return super().create(request, *args, **kwargs)
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel a booking"""
        booking = self.get_object()
        
        # Check permissions
        if booking.user != request.user and booking.slot.service.owner != request.user and request.user.role != 'admin':
            raise PermissionDenied('You cannot cancel this booking')
        
        # Cancel booking
        booking.status = 'cancelled'
        booking.save()
        
        # Free up the time slot
        booking.slot.status = 'free'
        booking.slot.save()
        
        serializer = self.get_serializer(booking)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def my_bookings(self, request):
        """Get current user's bookings"""
        bookings = self.get_queryset()
        serializer = self.get_serializer(bookings, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def service_bookings(self, request):
        """Get all bookings for services owned by current user"""
        if request.user.role not in ['staff', 'admin']:
            raise PermissionDenied('Only staff and admin can view service bookings')
        
        bookings = Booking.objects.filter(slot__service__owner=request.user)
        serializer = self.get_serializer(bookings, many=True)
        return Response(serializer.data)

