from django.db import models
from django.contrib.auth.models import User

class Prediction(models.Model):
    TIER_CHOICES = [
        ('tier1', 'Tier 1 (Metro) – Mumbai, Delhi, Bengaluru, Chennai, Kolkata, Hyderabad, Pune, Ahmedabad'),
        ('tier2', 'Tier 2 (Medium) – Lucknow, Nagpur, Indore, Bhopal, Coimbatore, Visakhapatnam, Surat, Jaipur, Chandigarh, Kochi'),
        ('tier3', 'Tier 3 (Small) – Mysore, Trivandrum, Guwahati, Bhubaneswar, Puri, Aurangabad, Jodhpur, Ranchi, Raipur, Dehradun, Madurai, Sambalpur, Brahmapur, Cuttack'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='predictions', null=True, blank=True)

    # 👇 NEW FIELD: manual city name entered by user
    city_name = models.CharField(max_length=100, blank=True, null=True, help_text="Specific city name entered by user")

    city_tier = models.CharField(max_length=10, choices=TIER_CHOICES)
    area = models.FloatField(help_text="Area in square feet")
    bhk = models.IntegerField(help_text="Number of bedrooms (1-5)")
    bathroom = models.IntegerField(help_text="Number of bathrooms (1-4)")
    current_year = models.IntegerField()
    future_year = models.IntegerField()
    predicted_price = models.FloatField(help_text="Predicted price in INR")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        username = self.user.username if self.user else 'Anonymous'
        city_info = f" ({self.city_name})" if self.city_name else ""
        return f"{username} | {self.get_city_tier_display()}{city_info} | {self.area} sq ft → ₹{self.predicted_price:,.2f}"

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Prediction"
        verbose_name_plural = "Predictions"


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} - {self.subject}"

    class Meta:
        ordering = ['-created_at']