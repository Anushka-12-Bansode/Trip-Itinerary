from django.db import transaction
from .models import ItineraryItem

from math import radians, sin, cos, asin, sqrt

SLOTS = ['Morning', 'Afternoon', 'Evening']
MAX_HOURS_PER_DAY = 8


def distance_km(a, b):
    """Straight-line distance between two places (haversine formula)."""
    if None in (a.latitude, a.longitude, b.latitude, b.longitude):
        return 0.0
    lat1, lon1, lat2, lon2 = map(
        radians, [a.latitude, a.longitude, b.latitude, b.longitude]
    )
    h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 6371 * 2 * asin(sqrt(h))


def select_places(places, capacity_hours):
    """Take the highest-rated places that fit in the total time available."""
    chosen, total = [], 0.0
    for place in sorted(places, key=lambda p: -float(p.rating)):
        hours = float(place.visit_hours)
        if total + hours <= capacity_hours:
            chosen.append(place)
            total += hours
    return chosen


def pick_seeds(places, count):
    """Pick one starting place per day, as far apart from each other as possible."""
    seeds = [places[0]]  # the highest-rated place
    while len(seeds) < count:
        rest = [p for p in places if p not in seeds]
        seeds.append(max(rest, key=lambda p: min(distance_km(p, s) for s in seeds)))
    return seeds


def order_by_proximity(places):
    """Order a day's places so each stop is the nearest unvisited one."""
    if not places:
        return []
    remaining = sorted(places, key=lambda p: -float(p.rating))
    route = [remaining.pop(0)]
    while remaining:
        nearest = min(remaining, key=lambda p: distance_km(route[-1], p))
        remaining.remove(nearest)
        route.append(nearest)
    return route


def build_plan(places, days, max_hours=MAX_HOURS_PER_DAY):
    """Return a list of `days` lists of places."""
    places = list(places)
    if not places:
        return [[] for _ in range(days)]

    chosen = select_places(places, days * max_hours)
    if not chosen:
        return [[] for _ in range(days)]

    seeds = pick_seeds(chosen, min(days, len(chosen)))
    buckets = [
        {'seed': s, 'places': [s], 'hours': float(s.visit_hours)} for s in seeds
    ]

    for place in chosen:
        if place in seeds:
            continue
        hours = float(place.visit_hours)
        options = [b for b in buckets if b['hours'] + hours <= max_hours]
        if not options:
            continue  # does not fit anywhere, so skip it
        best = min(options, key=lambda b: distance_km(place, b['seed']))
        best['places'].append(place)
        best['hours'] += hours

    plan = [order_by_proximity(b['places']) for b in buckets]
    plan += [[] for _ in range(days - len(plan))]  # empty days if places run out
    return plan


def generate_itinerary(city, days):
    """Build the itinerary for a City, in the same shape the React app uses."""
    plan = build_plan(city.places.all(), days)

    return {
        'city': city.name,
        'days': [
            {
                'day': day_number,
                'places': [
                    {
                        'id': p.id,
                        'name': p.name,
                        'category': p.category,
                        'hours': float(p.visit_hours),
                        'rating': float(p.rating),
                        'latitude': p.latitude,
                        'longitude': p.longitude,
                        'slot': SLOTS[i] if i < len(SLOTS) else 'Evening',
                    }
                    for i, p in enumerate(day_places)
                ],
            }
            for day_number, day_places in enumerate(plan, start=1)
        ],
    }

def trip_to_dict(trip):
    """Turn a Trip (with its items) into the shape React uses."""
    days = [{'day': n, 'places': []} for n in range(1, trip.days + 1)]

    for item in trip.items.all():  # already ordered by day_number, position
        p = item.place
        index = len(days[item.day_number - 1]['places'])
        days[item.day_number - 1]['places'].append({
            'id': p.id,
            'name': p.name,
            'category': p.category,
            'hours': float(p.visit_hours),
            'rating': float(p.rating),
            'latitude': p.latitude,
            'longitude': p.longitude,
            'slot': SLOTS[index] if index < len(SLOTS) else 'Evening',
        })

    return {
        'id': trip.id,
        'city': trip.city.name,
        'nights': trip.nights,
        'created_at': trip.created_at.isoformat(),
        'updated_at': trip.updated_at.isoformat(),
        'days': days,
    }


@transaction.atomic
def save_trip(trip, data):
    """Create or update a trip from validated data.

    `atomic` means that if any step fails, nothing is saved,
    so a trip is never left half-written.
    """
    trip.city = data['city_obj']
    trip.days = len(data['days'])
    trip.save()

    trip.items.all().delete()  # simplest way to update: rewrite the items
    ItineraryItem.objects.bulk_create([
        ItineraryItem(trip=trip, place_id=p['id'], day_number=day_number, position=position)
        for day_number, day in enumerate(data['days'], start=1)
        for position, p in enumerate(day['places'], start=1)
    ])
    return trip