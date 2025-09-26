from django.db import models
from django.contrib.auth.models import User
import uuid

class ScrapeJob(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    MAIN_CATEGORIES = [
        ('fitness', 'Fitness'),
        ('business', 'Business'),
        ('electronic_shop', 'Electronic Shops'),
        ('ebike', 'E-Bike Showrooms'),
        ('college', 'Colleges'),
        ('training_institute', 'Training Institutes'),
        ('salon', 'Salons'),
        ('boutique', 'Boutiques'),
        ('custom', 'Custom Category'),
    ]
    
    SUBCATEGORY_CHOICES = {
        'fitness': [
            ('crossfit', 'CrossFit Boxes'),
            ('yoga', 'Yoga Studios'),
            ('pilates', 'Pilates Studios'),
            ('martial_arts', 'Martial Arts & Boxing Gyms'),
            ('swimming', 'Swimming Pools & Aquatic Centers'),
            ('all_gyms', 'All Fitness Types'),
        ],
        'business': [
            ('startup', 'Startup Companies'),
            ('manufacturing', 'Manufacturing Companies'),
            ('consultant', 'Business Consultants'),
            ('all_business', 'All Business Types'),
        ],
        'default': [],
    }

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    location = models.CharField(max_length=200)
    main_category = models.CharField(max_length=20, choices=MAIN_CATEGORIES, default='ebike')
    subcategory = models.CharField(max_length=20, choices=SUBCATEGORY_CHOICES.get('default', []), blank=True, null=True)
    max_results = models.PositiveIntegerField(default=25)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    progress = models.IntegerField(default=0)
    total_found = models.IntegerField(default=0)
    error_message = models.TextField(blank=True, null=True)
    csv_file = models.FileField(upload_to='csv_files/', blank=True, null=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.main_category} - {self.subcategory or 'No subcategory'} in {self.location} - {self.status}"

class Gym(models.Model):
    scrape_job = models.ForeignKey(ScrapeJob, on_delete=models.CASCADE, related_name='gyms')
    name = models.CharField(max_length=300)
    address = models.TextField(blank=True)
    phone = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    website = models.URLField(max_length=500, blank=True)
    rating = models.CharField(max_length=10, blank=True)
    reviews_count = models.CharField(max_length=20, blank=True)
    category = models.CharField(max_length=100, blank=True)
    gym_type = models.CharField(max_length=50, blank=True)
    hours = models.TextField(blank=True)
    description = models.TextField(blank=True)
    membership_fee = models.CharField(max_length=100, blank=True)
    facilities = models.TextField(blank=True)
    equipment = models.TextField(blank=True)
    classes_offered = models.TextField(blank=True)
    trainers_available = models.CharField(max_length=10, blank=True)
    parking_available = models.CharField(max_length=10, blank=True)
    locker_rooms = models.CharField(max_length=10, blank=True)
    shower_facilities = models.CharField(max_length=10, blank=True)
    air_conditioning = models.CharField(max_length=10, blank=True)
    accessibility = models.CharField(max_length=50, blank=True)
    group_classes = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return self.name