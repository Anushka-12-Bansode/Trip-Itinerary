import { useState, useEffect } from 'react'
import { fetchCities } from './api'
import { Container, Row, Col, Card, Badge, Button } from 'react-bootstrap'
import { FaStar, FaMountain, FaLandmark, FaUmbrellaBeach } from 'react-icons/fa'
import { topPlaces } from './data/places'
import { useNavigate } from 'react-router-dom'

const categoryIcons = {
  Heritage: <FaLandmark />,
  Beach: <FaUmbrellaBeach />,
  Nature: <FaMountain />,
}

const Home = () => {
    const navigate = useNavigate()
  const [city, setCity] = useState('')
  const [days, setDays] = useState(3)
  const [error, setError] = useState('')
  const [cities, setCities] = useState([])

useEffect(() => {
  const controller = new AbortController()
  fetchCities(controller.signal)
    .then(setCities)
    .catch(() => {}) // suggestions are optional, so ignore failures
  return () => controller.abort()
}, [])

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!city.trim()) {
      setError('Please enter a destination.')
      return
    }
    if (days < 1 || days > 14) {
      setError('Days must be between 1 and 14.')
      return
    }
    setError('')
    navigate(`/itinerary?city=${encodeURIComponent(city.trim())}&days=${days}`)
  }

  const handlePlan = (place) => {
    setCity(place.name)
    setDays(place.days)
    setError('')
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  return (
    <>
      <div className="hero">
        <h2>Plan your trip in seconds</h2>
        <p>Enter a destination and the number of days.</p>

        <form className="search-form" onSubmit={handleSubmit}>
          <datalist id="city-options">
            {cities.map((c) => <option key={c.id} value={c.name} />)}
          </datalist>
          <input
            type="text"
            list="city-options"
            placeholder="Where do you want to go?"
            value={city}
            onChange={(e) => setCity(e.target.value)}
          />
          <input
            type="number"
            min="1"
            max="14"
            value={days}
            onChange={(e) => setDays(Number(e.target.value))}
          />
          <button type="submit" className="btn-primary-custom">
            Create Itinerary
          </button>
          {error && <p className="error-text">{error}</p>}
        </form>

        <p style={{ marginTop: '1rem' }}>
          {days} Days, {Math.max(days - 1, 0)} Nights
        </p>
      </div>

      <Container className="pb-5">
        <h3 className="section-title">Top Recommendations</h3>

        <Row xs={1} sm={2} md={3} className="g-4">
          {topPlaces.map((place) => (
            <Col key={place.id}>
              <Card className="place-card h-100">
                <div className={`card-banner ${place.category.toLowerCase()}`}>
                  {categoryIcons[place.category]}
                </div>

                <Card.Body className="d-flex flex-column">
                  <div className="d-flex justify-content-between align-items-start">
                    <div>
                      <Card.Title className="mb-0">{place.name}</Card.Title>
                      <small className="text-muted">{place.state}</small>
                    </div>
                    <Badge bg="warning" text="dark">
                      <FaStar /> {place.rating}
                    </Badge>
                  </div>

                  <Card.Text className="mt-3">{place.description}</Card.Text>

                  <div className="mt-auto d-flex justify-content-between align-items-center">
                    <small className="text-muted">
                      Suggested: {place.days} days
                    </small>
                    <Button
                      size="sm"
                      className="btn-plan"
                      onClick={() => handlePlan(place)}
                    >
                      Plan trip
                    </Button>
                  </div>
                </Card.Body>
              </Card>
            </Col>
          ))}
        </Row>
      </Container>
    </>
  )
}

export default Home