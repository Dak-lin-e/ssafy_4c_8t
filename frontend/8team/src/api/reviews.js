import { apiRequest } from './http'

const deviceId = () => {
  let id = localStorage.getItem('localhub-device-id')
  if (!id) {
    id = crypto.randomUUID()
    localStorage.setItem('localhub-device-id', id)
  }
  return id
}
const headers = () => ({ 'Content-Type': 'application/json', 'X-Device-Id': deviceId() })
const base = (placeId) => `/api/v1/places/${encodeURIComponent(placeId)}/reviews`

export const getReviews = (placeId) => apiRequest(base(placeId), { headers: { 'X-Device-Id': deviceId() } })
export const createReview = (placeId, body) => apiRequest(base(placeId), { method: 'POST', headers: headers(), body: JSON.stringify(body) })
export const updateReview = (placeId, id, body) => apiRequest(`${base(placeId)}/${id}`, { method: 'PUT', headers: headers(), body: JSON.stringify(body) })
export const deleteReview = (placeId, id, password) => apiRequest(`${base(placeId)}/${id}`, { method: 'DELETE', headers: headers(), body: JSON.stringify({ password }) })
export const toggleReviewLike = (placeId, id) => apiRequest(`${base(placeId)}/${id}/like`, { method: 'POST', headers: headers() })
