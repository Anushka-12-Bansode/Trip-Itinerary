import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { Spinner, Alert } from 'react-bootstrap'
import { FaArrowUp, FaArrowDown, FaTrash } from 'react-icons/fa'
import {
  fetchItinerary,
  fetchTrip,
  createTrip,
  updateTrip,
  toTripPayload,
} from './api'

const SLOTS = ['Morning', 'Afternoon', 'Evening']

// slots follow the position in the day, so they update after any change
const reslot = (places) =>
  places.map((p, i) => ({ ...p, slot: SLOTS[i] || 'Evening' }))

const Itinerary = () => {
  const [params] = useSearchParams()
  const city = params.get('city') || ''
  const days = Number(params.get('days')) || 0
  const tripId = params.get('trip') // present when editing a saved trip

  const [loading, setLoading] = useState(true)
  const [itinerary, setItinerary] = useState(null)
  const [savedId, setSavedId] = useState(null)
  const [message, setMessage] = useState(null)
  const [error, setError] = useState(null)
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    const controller = new AbortController()
    setLoading(true)
    setMessage(null)
    setSavedId(null)
    setError(null)

    const request = tripId
      ? fetchTrip(tripId, controller.signal).then((trip) => {
          setSavedId(trip.id)
          return { city: trip.city, days: trip.days }
        })
      : fetchItinerary(city, days, controller.signal)

    request
      .then((data) => {
        setItinerary(data)
        setLoading(false)
      })
      .catch((err) => {
        if (err.name === 'AbortError') return
        setItinerary(null)
        setError(err)
        setLoading(false)
      })

    return () => controller.abort()
  }, [city, days, tripId])

  // ----- editing -----
  const updateDays = (updater) => {
    setItinerary((prev) => ({ ...prev, days: updater(prev.days) }))
    setMessage(null)
  }

  const removePlace = (dayNumber, placeId) =>
    updateDays((allDays) =>
      allDays.map((d) =>
        d.day === dayNumber
          ? { ...d, places: reslot(d.places.filter((p) => p.id !== placeId)) }
          : d
      )
    )

  const movePlace = (dayNumber, index, direction) =>
    updateDays((allDays) =>
      allDays.map((d) => {
        if (d.day !== dayNumber) return d
        const target = index + direction
        if (target < 0 || target >= d.places.length) return d
        const copy = [...d.places]
        ;[copy[index], copy[target]] = [copy[target], copy[index]]
        return { ...d, places: reslot(copy) }
      })
    )

  const movePlaceToDay = (fromDay, placeId, toDay) =>
    updateDays((allDays) => {
      const place = allDays
        .find((d) => d.day === fromDay)
        .places.find((p) => p.id === placeId)

      return allDays.map((d) => {
        if (d.day === fromDay) {
          return { ...d, places: reslot(d.places.filter((p) => p.id !== placeId)) }
        }
        if (d.day === toDay) {
          return { ...d, places: reslot([...d.places, place]) }
        }
        return d
      })
    })

  // ----- saving -----
  const saveTrip = async () => {
    setSaving(true)
    setMessage(null)
    try {
      const payload = toTripPayload(itinerary)
      if (savedId) {
        await updateTrip(savedId, payload)
        setMessage({ type: 'success', text: 'Changes saved.' })
      } else {
        const trip = await createTrip(payload)
        setSavedId(trip.id) // the next click updates this trip, not a duplicate
        setMessage({ type: 'success', text: 'Trip saved! Find it in My Trips.' })
      }
    } catch (err) {
      setMessage({
        type: 'danger',
        text: err.status ? err.message : 'Could not reach the server.',
      })
    } finally {
      setSaving(false)
    }
  }

  if (loading) {
    return (
      <div className="container text-center">
        <Spinner animation="border" />
        <p className="mt-3">Loading your itinerary...</p>
      </div>
    )
  }

  if (!itinerary) {
    const serverDown = error && !error.status // fetch failed before any response
    return (
      <div className="container text-center">
        {serverDown ? (
          <>
            <h2>Could not reach the server</h2>
            <p>Make sure the Django server is running, then try again.</p>
            <Link to="/" className="btn-primary-custom">Back to Home</Link>
          </>
        ) : tripId ? (
          <>
            <h2>This saved trip was not found</h2>
            <Link to="/trips" className="btn-primary-custom">Back to My Trips</Link>
          </>
        ) : (
          <>
            <h2>
              {error?.status === 404
                ? `Sorry, we don't have "${city}" yet`
                : 'Something went wrong'}
            </h2>
            <p>{error?.message}</p>
            <Link to="/" className="btn-primary-custom">Back to Home</Link>
          </>
        )}
      </div>
    )
  }

  const totalDays = itinerary.days.length

  return (
    <div className="container">
      <div className="d-flex justify-content-between align-items-center flex-wrap gap-2 mb-3">
        <h2 className="section-title mb-0">
          {itinerary.city}: {totalDays} Days, {Math.max(totalDays - 1, 0)} Nights
        </h2>
        <button className="btn-primary-custom" onClick={saveTrip} disabled={saving}>
          {saving ? 'Saving...' : savedId ? 'Save Changes' : 'Save Trip'}
        </button>
      </div>

      {message && <Alert variant={message.type}>{message.text}</Alert>}

      {itinerary.days.map((day) => (
        <div className="day-card" key={day.day}>
          <h3>Day {day.day}</h3>

          {day.places.length === 0 ? (
            <p className="place-meta">No places planned for this day.</p>
          ) : (
            day.places.map((place, index) => (
              <div className="place" key={place.id}>
                <div>
                  <div className="place-name">{place.name}</div>
                  <div className="place-meta">
                    {place.category} · {place.hours} hrs · ★ {place.rating}
                  </div>
                </div>

                <div className="place-actions">
                  <span className="slot-badge">{place.slot}</span>

                  {totalDays > 1 && (
                    <select
                      className="day-select"
                      value=""
                      onChange={(e) =>
                        movePlaceToDay(day.day, place.id, Number(e.target.value))
                      }
                      aria-label="Move to another day"
                    >
                      <option value="" disabled>Move to…</option>
                      {itinerary.days
                        .filter((d) => d.day !== day.day)
                        .map((d) => (
                          <option key={d.day} value={d.day}>Day {d.day}</option>
                        ))}
                    </select>
                  )}

                  <button
                    className="icon-btn"
                    onClick={() => movePlace(day.day, index, -1)}
                    disabled={index === 0}
                    aria-label="Move up"
                  >
                    <FaArrowUp />
                  </button>
                  <button
                    className="icon-btn"
                    onClick={() => movePlace(day.day, index, 1)}
                    disabled={index === day.places.length - 1}
                    aria-label="Move down"
                  >
                    <FaArrowDown />
                  </button>
                  <button
                    className="icon-btn danger"
                    onClick={() => removePlace(day.day, place.id)}
                    aria-label="Remove place"
                  >
                    <FaTrash />
                  </button>
                </div>
              </div>
            ))
          )}
        </div>
      ))}

      <Link to={savedId ? '/trips' : '/'}>
        {savedId ? '← Back to My Trips' : '← Plan another trip'}
      </Link>
    </div>
  )
}

export default Itinerary