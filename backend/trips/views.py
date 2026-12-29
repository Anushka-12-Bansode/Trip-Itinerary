from django.shortcuts import render

# Create your views here.
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import City
from .serializers import CitySerializer, ItineraryRequestSerializer
from .services import generate_itinerary


@api_view(['GET'])
def city_list(request):
    cities = City.objects.all()
    return Response(CitySerializer(cities, many=True).data)


@api_view(['POST'])
def create_itinerary(request):
    serializer = ItineraryRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)  # returns a 400 with details if invalid

    city_name = serializer.validated_data['city'].strip()
    days = serializer.validated_data['days']

    city = City.objects.filter(name__iexact=city_name).first()
    if city is None:
        return Response(
            {'detail': f'We do not have "{city_name}" yet.'},
            status=status.HTTP_404_NOT_FOUND,
        )

    return Response(generate_itinerary(city, days))
