import { mockCities } from '../data/mockCities'

const SLOTS = ['Morning', 'Afternoon', 'Evening']

export function generateItinerary(city, days) {
  const cityData = mockCities[city.trim().toLowerCase()]
  if (!cityData) return null

  const ranked = [...cityData.places].sort((a, b) => b.rating - a.rating)

  const plan = Array.from({ length: days }, (_, i) => ({
    day: i + 1,
    places: ranked
      .slice(i * SLOTS.length, (i + 1) * SLOTS.length)
      .map((place, index) => ({ ...place, slot: SLOTS[index] })),
  }))

  return { city: cityData.name, days: plan }
}