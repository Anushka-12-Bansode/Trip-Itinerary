from rest_framework import serializers
from .models import City


class CitySerializer(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = ['id', 'name', 'state', 'country', 'description', 'suggested_days']


class ItineraryRequestSerializer(serializers.Serializer):
    city = serializers.CharField(max_length=100)
    days = serializers.IntegerField(min_value=1, max_value=14)