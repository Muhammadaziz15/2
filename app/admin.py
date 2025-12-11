from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import CustomUser, Service, TimeSlot, Booking


@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
    """Admin interface for CustomUser"""
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name')}),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        ('Role & Dates', {'fields': ('role', 'last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2', 'role'),
        }),
    )
    list_display = ('email', 'first_name', 'last_name', 'role', 'is_active', 'date_joined')
    list_filter = ('is_active', 'role', 'date_joined')
    search_fields = ('email', 'first_name', 'last_name')
    ordering = ('-date_joined',)


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    """Admin interface for Service"""
    list_display = ('name', 'owner', 'price', 'created_at')
    list_filter = ('created_at', 'owner')
    search_fields = ('name', 'description', 'owner__email')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    """Admin interface for TimeSlot"""
    list_display = ('service', 'date', 'start_time', 'end_time', 'status')
    list_filter = ('date', 'status', 'service')
    search_fields = ('service__name', 'date')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    """Admin interface for Booking"""
    list_display = ('id', 'user', 'slot', 'status', 'created_at')
    list_filter = ('status', 'created_at', 'slot__service')
    search_fields = ('user__email', 'slot__service__name')
    readonly_fields = ('created_at',)
