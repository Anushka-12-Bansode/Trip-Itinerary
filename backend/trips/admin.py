

# Register your models here.
from django.contrib import admin
from .models import City, Place, Trip, ItineraryItem


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ('name', 'state', 'suggested_days')
    search_fields = ('name',)


@admin.register(Place)
class PlaceAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'category', 'visit_hours', 'rating')
    list_filter = ('city', 'category')
    search_fields = ('name',)


class ItemInline(admin.TabularInline):
    model = ItineraryItem
    extra = 0


@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = ('city', 'days', 'user', 'created_at')
    inlines = [ItemInline]
