from rest_framework import serializers
from .models import City, Place


class CitySerializer(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = ['id', 'name', 'state', 'country', 'description', 'suggested_days']


class ItineraryRequestSerializer(serializers.Serializer):
    city = serializers.CharField(max_length=100)
    days = serializers.IntegerField(min_value=1, max_value=14)

class TripPlaceSerializer(serializers.Serializer):
    id = serializers.IntegerField()


class TripDaySerializer(serializers.Serializer):
    places = TripPlaceSerializer(many=True)


class TripWriteSerializer(serializers.Serializer):
    city = serializers.CharField(max_length=100)
    days = TripDaySerializer(many=True, min_length=1, max_length=14)

    def validate(self, data):
        city = City.objects.filter(name__iexact=data['city'].strip()).first()
        if city is None:
            raise serializers.ValidationError({'city': 'Unknown city.'})

        ids = [p['id'] for day in data['days'] for p in day['places']]
        if len(ids) != len(set(ids)):
            raise serializers.ValidationError({'days': 'A place appears more than once.'})

        valid = set(Place.objects.filter(city=city, id__in=ids).values_list('id', flat=True))
        if valid != set(ids):
            raise serializers.ValidationError({'days': 'Some places do not belong to this city.'})

        data['city_obj'] = city
        return data