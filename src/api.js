const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api'

async function request(path, options = {}) {
  const response = await fetch(`${API_URL}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })

  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    // 404 sends {detail: "..."}, 400 sends field errors such as {days: ["..."]}
    const message =
      data.detail || Object.values(data).flat().join(' ') || 'Something went wrong.'
    const error = new Error(message)
    error.status = response.status
    throw error
  }
  return data
}

export const fetchCities = (signal) => request('/cities/', { signal })

export const fetchItinerary = (city, days, signal) =>
  request('/itineraries/', {
    method: 'POST',
    body: JSON.stringify({ city, days }),
    signal,
  })