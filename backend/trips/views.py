from django.shortcuts import render

# Create your views here.
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from django.shortcuts import get_object_or_404

from .models import City, Trip
from .serializers import CitySerializer, ItineraryRequestSerializer, TripWriteSerializer
from .services import generate_itinerary, trip_to_dict, save_trip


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

def trip_queryset():
    # select_related / prefetch_related avoid running one query per place
    return Trip.objects.select_related('city').prefetch_related('items__place')


@api_view(['GET', 'POST'])
def trip_list(request):
    if request.method == 'GET':
        trips = trip_queryset().order_by('-created_at')
        return Response([trip_to_dict(t) for t in trips])

    serializer = TripWriteSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    trip = save_trip(Trip(), serializer.validated_data)
    return Response(
        trip_to_dict(get_object_or_404(trip_queryset(), pk=trip.pk)),
        status=status.HTTP_201_CREATED,
    )


@api_view(['GET', 'PUT', 'DELETE'])
def trip_detail(request, pk):
    trip = get_object_or_404(trip_queryset(), pk=pk)

    if request.method == 'GET':
        return Response(trip_to_dict(trip))

    if request.method == 'DELETE':
        trip.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    serializer = TripWriteSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    save_trip(trip, serializer.validated_data)
    return Response(trip_to_dict(get_object_or_404(trip_queryset(), pk=pk)))
