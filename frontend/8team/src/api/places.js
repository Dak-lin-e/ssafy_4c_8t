import { apiRequest } from './http'

export function getPlaces({ page = 1, size = 100, sort = 'name' } = {}) {
  const params = new URLSearchParams({ page: String(page), size: String(size), sort })
  return apiRequest(`/api/v1/places?${params}`)
}

export function getContentTypes() {
  return apiRequest('/api/v1/places/content-types')
}

export function getPlaceDetail(contentId) {
  return apiRequest(`/api/v1/places/${encodeURIComponent(contentId)}`)
}
