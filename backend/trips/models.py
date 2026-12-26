# Create your models here.
from django.conf import settings
from django.db import models


class City(models.Model):
    name = models.CharField(max_length=100, unique=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, default='India')
    description = models.TextField(blank=True)
    suggested_days = models.PositiveSmallIntegerField(default=3)

    class Meta:
        verbose_name_plural = 'cities'
        ordering = ['name']

    def __str__(self):
        return self.name


class Place(models.Model):
    CATEGORIES = [
        ('Heritage', 'Heritage'),
        ('Nature', 'Nature'),
        ('Beach', 'Beach'),
        ('Food & Shopping', 'Food & Shopping'),
    ]

    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='places')
    name = models.CharField(max_length=150)
    category = models.CharField(max_length=30, choices=CATEGORIES)
    visit_hours = models.DecimalField(max_digits=3, decimal_places=1, default=1)
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=4.0)
    entry_fee = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    opening_time = models.TimeField(null=True, blank=True)
    closing_time = models.TimeField(null=True, blank=True)

    class Meta:
        ordering = ['-rating']
        indexes = [models.Index(fields=['city', 'rating'])]

    def __str__(self):
        return f'{self.name} ({self.city.name})'


class Trip(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name='trips',
    )  # nullable until we add login
    city = models.ForeignKey(City, on_delete=models.CASCADE)
    days = models.PositiveSmallIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def nights(self):
        return max(self.days - 1, 0)

    def __str__(self):
        return f'{self.city.name}: {self.days} days'


class ItineraryItem(models.Model):
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name='items')
    place = models.ForeignKey(Place, on_delete=models.CASCADE)
    day_number = models.PositiveSmallIntegerField()
    position = models.PositiveSmallIntegerField()  # order within the day

    class Meta:
        ordering = ['day_number', 'position']