import { useState } from 'react'
import { Link } from 'react-router-dom'
import { FaTrash, FaPen } from 'react-icons/fa'

const loadTrips = () => {
  try {
    return JSON.parse(localStorage.getItem('savedTrips')) || []
  } catch {
    return []
  }
}

const formatDate = (iso) =>
  new Date(iso).toLocaleDateString('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  })

const MyTrips = () => {
  const [trips, setTrips] = useState(loadTrips)

  const deleteTrip = (id) => {
    const updated = trips.filter((t) => t.id !== id)
    localStorage.setItem('savedTrips', JSON.stringify(updated))
    setTrips(updated)
  }

  if (trips.length === 0) {
    return (
      <div className="container">
        <h2 className="section-title">My Trips</h2>
        <p>No saved trips yet.</p>
        <Link to="/">Plan your first trip</Link>
      </div>
    )
  }

  return (
    <div className="container">
      <h2 className="section-title">My Trips</h2>

      <div className="trips-grid">
        {trips.map((trip) => {
          const nights = Math.max(trip.days.length - 1, 0)
          // trips saved with the earlier version only have `savedAt`
          const created = trip.createdAt ? formatDate(trip.createdAt) : trip.savedAt

          return (
            <div className="trip-card" key={trip.id}>
              <h4 className="mb-1">{trip.city}</h4>
              <div className="text-muted">
                {trip.days.length} Days, {nights} Nights
              </div>
              <small className="text-muted d-block mt-1">
                Itinerary created on: {created}
              </small>
              {trip.updatedAt && (
                <small className="text-muted d-block">
                  Last edited: {formatDate(trip.updatedAt)}
                </small>
              )}

              <div className="trip-actions">
                <Link to={`/itinerary?trip=${trip.id}`} className="btn-outline-custom">
                  <FaPen /> Edit
                </Link>
                <button
                  className="icon-btn danger"
                  onClick={() => deleteTrip(trip.id)}
                  aria-label="Delete trip"
                >
                  <FaTrash />
                </button>
              </div>

              <details className="mt-3">
                <summary>View plan</summary>
                {trip.days.map((day) => (
                  <div key={day.day} className="mt-2">
                    <strong>Day {day.day}</strong>
                    <ul className="mb-1">
                      {day.places.length === 0 && <li>No places planned</li>}
                      {day.places.map((p) => (
                        <li key={p.id}>
                          {p.name} <span className="text-muted">({p.slot})</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                ))}
              </details>
            </div>
          )
        })}
      </div>
    </div>
  )
}

export default MyTrips