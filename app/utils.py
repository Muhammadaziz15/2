"""
Utility functions and helpers for the Service Booking API
"""

from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import get_user_model
from datetime import datetime, timedelta

User = get_user_model()


def create_error_response(message, status_code=status.HTTP_400_BAD_REQUEST):
    """
    Helper function to create consistent error responses
    
    Args:
        message (str): Error message
        status_code (int): HTTP status code
    
    Returns:
        Response: DRF Response object with error
    """
    return Response(
        {'error': message, 'timestamp': datetime.now().isoformat()},
        status=status_code
    )


def create_success_response(data=None, message=None, status_code=status.HTTP_200_OK):
    """
    Helper function to create consistent success responses
    
    Args:
        data (dict): Response data
        message (str): Success message
        status_code (int): HTTP status code
    
    Returns:
        Response: DRF Response object with success data
    """
    response_data = {'timestamp': datetime.now().isoformat()}
    
    if message:
        response_data['message'] = message
    
    if data:
        response_data['data'] = data
    
    return Response(response_data, status=status_code)


def get_user_role_display(role):
    """
    Get display name for user role
    
    Args:
        role (str): Role code (user, staff, admin)
    
    Returns:
        str: Display name
    """
    role_map = {
        'user': 'Regular User',
        'staff': 'Service Provider',
        'admin': 'Administrator'
    }
    return role_map.get(role, 'Unknown')


def is_staff_or_admin(user):
    """
    Check if user is staff or admin
    
    Args:
        user: User object
    
    Returns:
        bool: True if staff or admin
    """
    return user.is_authenticated and user.role in ['staff', 'admin']


def is_admin(user):
    """
    Check if user is admin
    
    Args:
        user: User object
    
    Returns:
        bool: True if admin
    """
    return user.is_authenticated and user.role == 'admin'


def get_date_range(days=7):
    """
    Get date range for upcoming days
    
    Args:
        days (int): Number of days to include
    
    Returns:
        tuple: (start_date, end_date)
    """
    today = datetime.now().date()
    end_date = today + timedelta(days=days)
    return (today, end_date)


def format_datetime(dt):
    """
    Format datetime to ISO format
    
    Args:
        dt: Datetime object
    
    Returns:
        str: Formatted datetime string
    """
    if dt:
        return dt.isoformat()
    return None


class APIUtils:
    """Utility class for API operations"""
    
    @staticmethod
    def get_paginated_response(queryset, serializer_class, page=1, page_size=10):
        """
        Get paginated response for queryset
        
        Args:
            queryset: Django queryset
            serializer_class: Serializer class
            page (int): Page number
            page_size (int): Items per page
        
        Returns:
            dict: Paginated response data
        """
        start = (page - 1) * page_size
        end = start + page_size
        
        items = queryset[start:end]
        serializer = serializer_class(items, many=True)
        
        return {
            'count': queryset.count(),
            'page': page,
            'page_size': page_size,
            'total_pages': (queryset.count() + page_size - 1) // page_size,
            'results': serializer.data
        }
    
    @staticmethod
    def filter_by_date_range(queryset, start_date, end_date, date_field='date'):
        """
        Filter queryset by date range
        
        Args:
            queryset: Django queryset
            start_date: Start date
            end_date: End date
            date_field (str): Name of date field in model
        
        Returns:
            QuerySet: Filtered queryset
        """
        filter_kwargs = {
            f'{date_field}__gte': start_date,
            f'{date_field}__lte': end_date
        }
        return queryset.filter(**filter_kwargs)
    
    @staticmethod
    def get_user_stats(user):
        """
        Get statistics for user
        
        Args:
            user: User object
        
        Returns:
            dict: User statistics
        """
        from app.models import Booking, Service
        
        bookings = Booking.objects.filter(user=user)
        
        stats = {
            'total_bookings': bookings.count(),
            'active_bookings': bookings.filter(status='booked').count(),
            'cancelled_bookings': bookings.filter(status='cancelled').count(),
            'is_provider': user.role in ['staff', 'admin']
        }
        
        if stats['is_provider']:
            services = Service.objects.filter(owner=user)
            stats['total_services'] = services.count()
            stats['total_slots'] = services.count()  # Simplified
        
        return stats
