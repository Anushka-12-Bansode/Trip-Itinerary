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

class TripApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.city = City.objects.create(name='Testville')
        self.other_city = City.objects.create(name='Elsewhere')
        self.p = [make_place(self.city, f'P{i}', 4.0 + i / 10, 10, 10) for i in range(4)]
        self.foreign = make_place(self.other_city, 'Foreign', 4.5, 30, 30)

    def payload(self, *groups):
        return {'city': 'Testville', 'days': [{'places': [{'id': i} for i in g]} for g in groups]}

    def create_trip(self):
        ids = [p.id for p in self.p]
        return self.client.post(
            '/api/trips/', self.payload(ids[:2], ids[2:]), format='json'
        )

    def test_create_trip(self):
        response = self.create_trip()
        self.assertEqual(response.status_code, 201)
        body = response.json()
        self.assertEqual(body['city'], 'Testville')
        self.assertEqual(len(body['days']), 2)
        self.assertEqual(body['days'][0]['places'][0]['slot'], 'Morning')

    def test_list_trips(self):
        self.create_trip()
        response = self.client.get('/api/trips/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

    def test_update_trip_replaces_items(self):
        trip_id = self.create_trip().json()['id']
        ids = [p.id for p in self.p]
        response = self.client.put(
            f'/api/trips/{trip_id}/', self.payload(ids[:1]), format='json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()['days']), 1)
        self.assertEqual(len(response.json()['days'][0]['places']), 1)

    def test_delete_trip(self):
        trip_id = self.create_trip().json()['id']
        self.assertEqual(self.client.delete(f'/api/trips/{trip_id}/').status_code, 204)
        self.assertEqual(self.client.get(f'/api/trips/{trip_id}/').status_code, 404)

    def test_place_from_another_city_is_rejected(self):
        response = self.client.post(
            '/api/trips/', self.payload([self.foreign.id]), format='json'
        )
        self.assertEqual(response.status_code, 400)

    def test_duplicate_place_is_rejected(self):
        pid = self.p[0].id
        response = self.client.post(
            '/api/trips/', self.payload([pid], [pid]), format='json'
        )
        self.assertEqual(response.status_code, 400)

    def test_unknown_trip_returns_404(self):
        self.assertEqual(self.client.get('/api/trips/999/').status_code, 404)