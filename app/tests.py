import pytest
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from app.models import Service, TimeSlot, Booking
from datetime import date, time, timedelta

User = get_user_model()


class CustomUserTestCase(TestCase):
    """Test cases for CustomUser model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User',
            role='user'
        )
    
    def test_create_user(self):
        """Test creating a user"""
        self.assertEqual(self.user.email, 'test@example.com')
        self.assertEqual(self.user.role, 'user')
        self.assertTrue(self.user.check_password('testpass123'))
    
    def test_create_staff_user(self):
        """Test creating a staff user"""
        staff = User.objects.create_user(
            email='staff@example.com',
            password='staffpass123',
            first_name='Staff',
            last_name='User',
            role='staff'
        )
        self.assertEqual(staff.role, 'staff')


class ServiceAPITestCase(TestCase):
    """Test cases for Service API endpoints"""
    
    def setUp(self):
        self.client = APIClient()
        self.staff_user = User.objects.create_user(
            email='staff@example.com',
            password='staffpass123',
            role='staff'
        )
        self.regular_user = User.objects.create_user(
            email='user@example.com',
            password='userpass123',
            role='user'
        )
        self.service = Service.objects.create(
            name='Test Service',
            description='Test Description',
            price='50.00',
            owner=self.staff_user
        )
    
    def test_list_services(self):
        """Test listing services (public endpoint)"""
        response = self.client.get('/api/services/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
    
    def test_retrieve_service(self):
        """Test retrieving a single service"""
        response = self.client.get(f'/api/services/{self.service.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], 'Test Service')
    
    def test_create_service_as_staff(self):
        """Test creating service as staff user"""
        self.client.force_authenticate(user=self.staff_user)
        response = self.client.post('/api/services/', {
            'name': 'New Service',
            'description': 'New Description',
            'price': '75.00'
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    
    def test_create_service_as_regular_user(self):
        """Test that regular user cannot create service"""
        self.client.force_authenticate(user=self.regular_user)
        response = self.client.post('/api/services/', {
            'name': 'New Service',
            'description': 'New Description',
            'price': '75.00'
        })
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class BookingAPITestCase(TestCase):
    """Test cases for Booking API endpoints"""
    
    def setUp(self):
        self.client = APIClient()
        self.staff_user = User.objects.create_user(
            email='staff@example.com',
            password='staffpass123',
            role='staff'
        )
        self.regular_user = User.objects.create_user(
            email='user@example.com',
            password='userpass123',
            role='user'
        )
        self.service = Service.objects.create(
            name='Test Service',
            price='50.00',
            owner=self.staff_user
        )
        self.slot = TimeSlot.objects.create(
            service=self.service,
            date=date.today() + timedelta(days=1),
            start_time=time(10, 0),
            end_time=time(11, 0),
            status='free'
        )
    
    def test_create_booking(self):
        """Test creating a booking"""
        self.client.force_authenticate(user=self.regular_user)
        response = self.client.post('/api/bookings/', {
            'slot': self.slot.id
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['status'], 'booked')
