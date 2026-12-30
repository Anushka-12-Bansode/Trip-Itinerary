import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Spinner, Alert } from 'react-bootstrap'
import { FaTrash, FaPen } from 'react-icons/fa'
import { fetchTrips, deleteTrip } from './api'

const formatDate = (iso) =>
  new Date(iso).toLocaleDateString('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  })

const MyTrips = () => {
  const [trips, setTrips] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    const controller = new AbortController()
    fetchTrips(controller.signal)
      .then((data) => {
        setTrips(data)
        setLoading(false)
      })
      .catch((err) => {
        if (err.name === 'AbortError') return
        setError(err)
        setLoading(false)
      })
    return () => controller.abort()
  }, [])

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this trip?')) return
    try {
      await deleteTrip(id)
      setTrips((prev) => prev.filter((t) => t.id !== id))
    } catch {
      setError(new Error('Could not delete the trip.'))
    }
  }

  if (loading) {
    return (
      <div className="container text-center">
        <Spinner animation="border" />
        <p className="mt-3">Loading your trips...</p>
      </div>
    )
  }

  if (error && trips.length === 0) {
    return (
      <div className="container">
        <h2 className="section-title">My Trips</h2>
        <Alert variant="danger">
          {error.status ? error.message : 'Could not reach the server. Is Django running?'}
        </Alert>
      </div>
    )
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
      {error && <Alert variant="danger">{error.message}</Alert>}

      <div className="trips-grid">
        {trips.map((trip) => (
          <div className="trip-card" key={trip.id}>
            <h4 className="mb-1">{trip.city}</h4>
            <div className="text-muted">
              {trip.days.length} Days, {trip.nights} Nights
            </div>
            <small className="text-muted d-block mt-1">
              Itinerary created on: {formatDate(trip.created_at)}
            </small>
            {trip.updated_at !== trip.created_at && (
              <small className="text-muted d-block">
                Last edited: {formatDate(trip.updated_at)}
              </small>
            )}

            <div className="trip-actions">
              <Link to={`/itinerary?trip=${trip.id}`} className="btn-outline-custom">
                <FaPen /> Edit
              </Link>
              <button
                className="icon-btn danger"
                onClick={() => handleDelete(trip.id)}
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
        ))}
      </div>
    </div>
  )
}

export default MyTrips