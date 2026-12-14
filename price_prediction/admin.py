from django.contrib import admin
from .models import Prediction, ContactMessage

@admin.register(Prediction)
class PredictionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'city_tier', 'city_name', 'area', 'bhk', 'bathroom', 'current_year', 'future_year', 'predicted_price', 'created_at')
    list_filter = ('user', 'city_tier', 'current_year', 'created_at')
    search_fields = ('user__username', 'city_tier', 'city_name', 'area', 'bhk')
    readonly_fields = ('created_at',)
    fieldsets = (
        ('User Information', {
            'fields': ('user',)
        }),
        ('Location Details', {
            'fields': ('city_tier', 'city_name')
        }),
        ('Input Details', {
            'fields': ('area', 'bhk', 'bathroom', 'current_year', 'future_year')
        }),
        ('Prediction Result', {
            'fields': ('predicted_price',)
        }),
        ('Metadata', {
            'fields': ('created_at',)
        }),
    )


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'created_at', 'is_read')
    list_filter = ('is_read', 'created_at')
    search_fields = ('name', 'email', 'subject')