from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import get_user_model
from .models import Service, TimeSlot, Booking
from django.utils import timezone

User = get_user_model()


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Custom JWT token serializer that includes user info"""
    
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        # Add custom claims
        token['user_id'] = user.id
        token['email'] = user.email
        token['role'] = user.role
        return token
    
    def validate(self, attrs):
        data = super().validate(attrs)
        # Add user info to response
        data['user'] = {
            'id': self.user.id,
            'email': self.user.email,
            'role': self.user.role,
            'first_name': self.user.first_name,
            'last_name': self.user.last_name,
        }
        return data


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True, min_length=8)
    
    class Meta:
        model = User
        fields = ('id', 'email', 'first_name', 'last_name', 'password', 'password_confirm', 'role')
        read_only_fields = ('id',)
    
    def validate(self, data):
        if data['password'] != data.pop('password_confirm'):
            raise serializers.ValidationError("Passwords must match")
        return data
    
    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user


class UserDetailSerializer(serializers.ModelSerializer):
    """Serializer for user profile details"""
    
    class Meta:
        model = User
        fields = ('id', 'email', 'first_name', 'last_name', 'role', 'date_joined', 'is_active')
        read_only_fields = ('id', 'date_joined', 'is_active')


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer for changing password"""
    old_password = serializers.CharField(write_only=True, required=True)
    new_password = serializers.CharField(write_only=True, required=True, min_length=8)
    new_password_confirm = serializers.CharField(write_only=True, required=True, min_length=8)
    
    def validate(self, data):
        if data['new_password'] != data['new_password_confirm']:
            raise serializers.ValidationError("New passwords must match")
        return data
    
    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Old password is incorrect")
        return value


class ServiceSerializer(serializers.ModelSerializer):
    """Serializer for Service model"""
    owner_email = serializers.CharField(source='owner.email', read_only=True)
    
    class Meta:
        model = Service
        fields = ('id', 'name', 'description', 'price', 'owner', 'owner_email', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at', 'owner')
    
    def create(self, validated_data):
        validated_data['owner'] = self.context['request'].user
        return super().create(validated_data)


class TimeSlotSerializer(serializers.ModelSerializer):
    """Serializer for TimeSlot model"""
    service_name = serializers.CharField(source='service.name', read_only=True)
    is_available = serializers.SerializerMethodField()
    
    class Meta:
        model = TimeSlot
        fields = ('id', 'service', 'service_name', 'date', 'start_time', 'end_time', 
                  'status', 'is_available', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')
    
    def get_is_available(self, obj):
        return obj.status == 'free'


class BookingSerializer(serializers.ModelSerializer):
    """Serializer for Booking model"""
    slot_details = TimeSlotSerializer(source='slot', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    service_name = serializers.CharField(source='slot.service.name', read_only=True)
    
    class Meta:
        model = Booking
        fields = ('id', 'slot', 'slot_details', 'user', 'user_email', 'service_name', 
                  'created_at', 'status')
        read_only_fields = ('id', 'user', 'user_email', 'created_at')
    
    def validate_slot(self, value):
        """Validate that slot is available"""
        if value.status != 'free':
            raise serializers.ValidationError("This time slot is not available for booking")
        
        # Check if user already has a booking for this slot
        user = self.context['request'].user
        if Booking.objects.filter(slot=value, user=user, status='booked').exists():
            raise serializers.ValidationError("You already have a booking for this time slot")
        
        return value
    
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        # Update slot status to booked
        slot = validated_data['slot']
        slot.status = 'booked'
        slot.save()
        return super().create(validated_data)
