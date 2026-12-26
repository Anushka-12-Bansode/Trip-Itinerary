from django.core.management.base import BaseCommand
from trips.models import City, Place

# (name, category, visit_hours, rating, latitude, longitude)
# Coordinates are approximate, so check them later on a map.
DATA = {
    'Jaipur': {
        'state': 'Rajasthan',
        'suggested_days': 3,
        'description': 'Forts, palaces and colourful bazaars in the Pink City.',
        'places': [
            ('Amber Fort', 'Heritage', 3, 4.7, 26.9855, 75.8513),
            ('City Palace', 'Heritage', 2, 4.5, 26.9258, 75.8237),
            ('Hawa Mahal', 'Heritage', 1, 4.4, 26.9239, 75.8267),
            ('Jal Mahal', 'Nature', 1, 4.2, 26.9535, 75.8466),
            ('Jantar Mantar', 'Heritage', 1.5, 4.4, 26.9247, 75.8244),
            ('Nahargarh Fort', 'Heritage', 2, 4.5, 26.9373, 75.8155),
            ('Johari Bazaar', 'Food & Shopping', 2, 4.3, 26.9186, 75.8277),
            ('Chokhi Dhani', 'Food & Shopping', 3, 4.4, 26.7686, 75.8330),
            ('Albert Hall Museum', 'Heritage', 1.5, 4.3, 26.9119, 75.8195),
        ],
    },
    'Goa': {
        'state': 'Goa',
        'suggested_days': 4,
        'description': 'Sandy beaches, old churches and a relaxed nightlife.',
        'places': [
            ('Baga Beach', 'Beach', 3, 4.4, 15.5567, 73.7517),
            ('Fort Aguada', 'Heritage', 1.5, 4.5, 15.4925, 73.7732),
            ('Basilica of Bom Jesus', 'Heritage', 1, 4.6, 15.5009, 73.9116),
            ('Anjuna Flea Market', 'Food & Shopping', 2, 4.2, 15.5736, 73.7410),
            ('Dudhsagar Falls', 'Nature', 4, 4.7, 15.3144, 74.3143),
            ('Palolem Beach', 'Beach', 3, 4.6, 15.0100, 74.0232),
            ('Fontainhas Old Quarter', 'Heritage', 2, 4.4, 15.4977, 73.8337),
            ('Chapora Fort', 'Heritage', 1.5, 4.3, 15.6056, 73.7364),
            ('Sunset Cruise, Mandovi', 'Nature', 2, 4.3, 15.4989, 73.8278),
        ],
    },
    'Manali': {
        'state': 'Himachal Pradesh',
        'suggested_days': 5,
        'description': 'Snowy mountains, valleys and adventure sports.',
        'places': [
            ('Solang Valley', 'Nature', 4, 4.6, 32.3166, 77.1567),
            ('Hadimba Temple', 'Heritage', 1, 4.5, 32.2483, 77.1779),
            ('Old Manali', 'Food & Shopping', 2, 4.4, 32.2565, 77.1800),
            ('Mall Road', 'Food & Shopping', 2, 4.2, 32.2432, 77.1892),
            ('Jogini Waterfall', 'Nature', 3, 4.4, 32.2733, 77.1894),
            ('Vashisht Hot Springs', 'Nature', 1.5, 4.3, 32.2646, 77.1898),
            ('Rohtang Pass', 'Nature', 5, 4.7, 32.3716, 77.2466),
            ('Naggar Castle', 'Heritage', 2, 4.3, 32.1220, 77.1730),
            ('Beas River Walk', 'Nature', 1, 4.1, 32.2450, 77.1850),
        ],
    },
}


class Command(BaseCommand):
    help = 'Load sample cities and places into the database'

    def handle(self, *args, **options):
        for city_name, info in DATA.items():
            city, _ = City.objects.update_or_create(
                name=city_name,
                defaults={
                    'state': info['state'],
                    'suggested_days': info['suggested_days'],
                    'description': info['description'],
                },
            )
            for name, category, hours, rating, lat, lng in info['places']:
                Place.objects.update_or_create(
                    city=city,
                    name=name,
                    defaults={
                        'category': category,
                        'visit_hours': hours,
                        'rating': rating,
                        'latitude': lat,
                        'longitude': lng,
                    },
                )
            self.stdout.write(f'{city_name}: {len(info["places"])} places loaded')

        self.stdout.write(self.style.SUCCESS('Seeding complete.'))