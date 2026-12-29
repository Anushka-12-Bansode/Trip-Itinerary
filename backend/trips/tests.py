from django.test import TestCase
from rest_framework.test import APIClient

from .models import City, Place
from .services import generate_itinerary, MAX_HOURS_PER_DAY


def make_place(city, name, rating, lat, lng, hours=2):
    return Place.objects.create(
        city=city, name=name, category='Heritage',
        rating=rating, visit_hours=hours, latitude=lat, longitude=lng,
    )


class GeneratorTests(TestCase):
    def setUp(self):
        self.city = City.objects.create(name='Testville')

    def test_nearby_places_share_a_day(self):
        # two places near (10, 10) and two near (20, 20)
        make_place(self.city, 'A1', 4.9, 10.00, 10.00)
        make_place(self.city, 'B1', 4.8, 20.00, 20.00)
        make_place(self.city, 'A2', 4.7, 10.01, 10.01)
        make_place(self.city, 'B2', 4.6, 20.01, 20.01)

        result = generate_itinerary(self.city, 2)
        groups = [{p['name'] for p in d['places']} for d in result['days']]

        self.assertIn({'A1', 'A2'}, groups)
        self.assertIn({'B1', 'B2'}, groups)

    def test_day_never_exceeds_max_hours(self):
        for i in range(10):
            make_place(self.city, f'P{i}', 4.0 + i / 100, 10 + i / 100, 10, hours=3)

        result = generate_itinerary(self.city, 2)
        for day in result['days']:
            self.assertLessEqual(sum(p['hours'] for p in day['places']), MAX_HOURS_PER_DAY)

    def test_no_place_is_repeated(self):
        for i in range(8):
            make_place(self.city, f'P{i}', 4.0 + i / 100, 10 + i, 10)

        result = generate_itinerary(self.city, 3)
        ids = [p['id'] for d in result['days'] for p in d['places']]
        self.assertEqual(len(ids), len(set(ids)))

    def test_too_few_places_leaves_empty_days(self):
        make_place(self.city, 'Only1', 4.5, 10, 10)
        make_place(self.city, 'Only2', 4.4, 11, 11)

        result = generate_itinerary(self.city, 5)
        self.assertEqual(len(result['days']), 5)
        self.assertEqual(sum(1 for d in result['days'] if not d['places']), 3)

    def test_city_with_no_places(self):
        result = generate_itinerary(self.city, 3)
        self.assertEqual(len(result['days']), 3)
        self.assertTrue(all(d['places'] == [] for d in result['days']))

    def test_one_day_trip(self):
        for i in range(6):
            make_place(self.city, f'P{i}', 4.0 + i / 100, 10 + i / 100, 10)

        result = generate_itinerary(self.city, 1)
        self.assertEqual(len(result['days']), 1)
        self.assertEqual(len(result['days'][0]['places']), 4)  # 4 places x 2 hrs = 8


class ApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.city = City.objects.create(name='Testville')
        for i in range(4):
            make_place(self.city, f'P{i}', 4.0 + i / 10, 10 + i / 100, 10)

    def test_city_list(self):
        response = self.client.get('/api/cities/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]['name'], 'Testville')

    def test_create_itinerary(self):
        response = self.client.post(
            '/api/itineraries/', {'city': 'testville', 'days': 2}, format='json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()['days']), 2)

    def test_unknown_city_returns_404(self):
        response = self.client.post(
            '/api/itineraries/', {'city': 'Paris', 'days': 2}, format='json'
        )
        self.assertEqual(response.status_code, 404)

    def test_invalid_days_returns_400(self):
        response = self.client.post(
            '/api/itineraries/', {'city': 'Testville', 'days': 0}, format='json'
        )
        self.assertEqual(response.status_code, 400)