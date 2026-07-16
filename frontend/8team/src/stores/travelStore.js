import { defineStore } from 'pinia'
import { getContentTypes, getPlaceDetail, getPlaces } from '@/api/places'
import { createReview, deleteReview, getReviews, toggleReviewLike, updateReview } from '@/api/reviews'

const PAGE_SIZE = 100

const DEFAULT_CATEGORIES = [
  '전체',
  '관광지',
  '레포츠',
  '문화시설',
  '쇼핑',
  '숙박',
  '여행코스',
  '음식점',
  '축제·행사',
]

const savedLikedReviewIds = () => {
  try {
    return JSON.parse(localStorage.getItem('localhub-liked-review-ids')) || []
  } catch {
    return []
  }
}

const normalizeBackendPlace = (item) => {
  return {
    ...item,
    id: String(item.id ?? item.content_id ?? ''),
    content_id: String(item.content_id ?? item.id ?? ''),
    content_type_id: Number(item.content_type_id),
    content_type: item.content_type ?? '',
    content_type_name: item.content_type_name ?? '',
    title: item.title ?? '',
    address: item.address ?? null,
    address1: item.address1 ?? null,
    address2: item.address2 ?? null,
    image_url: item.image_url ?? null,
    thumbnail_url: item.thumbnail_url ?? null,
    view_count: Number(item.view_count ?? 0),
    like_count: Number(item.like_count ?? 0),
    average_rating: Number(item.average_rating ?? 0),
    review_count: Number(item.review_count ?? 0),
  }
}

export const useTravelStore = defineStore('travel', {
  id: 'travel',
  state: () => ({
    contentTypes: [], // DB 기반 카테고리(아이디, 이름, count)
    categories: DEFAULT_CATEGORIES.slice(),
    selectedCategory: '전체',
    searchQuery: '',
    sortBy: 'name',
    places: [],
    reviews: [],
    reviewStats: {},
    likedReviewIds: savedLikedReviewIds(),
    selectedPlaceId: null,
    placeDetails: {},
    detailLoading: false,
    detailError: '',
    loading: false,
    error: '',
    visibleCount: 18,
  }),
  getters: {
    statsByPlace(state) {
      return state.reviewStats
    },
    filteredPlaces(state) {
      const query = state.searchQuery.trim().toLowerCase()
      const result = state.places.filter(
        (place) =>
          (state.selectedCategory === '전체' || place.content_type_name === state.selectedCategory) &&
          (!query || `${place.title || ''} ${place.address || ''}`.toLowerCase().includes(query))
      )
      const stats = this.statsByPlace
      return result.sort((a, b) => {
        const aTitle = (a.title || '').trim()
        const bTitle = (b.title || '').trim()

        if (state.sortBy === 'rating') {
          return (stats[b.content_id]?.average || b.average_rating || 0) - (stats[a.content_id]?.average || a.average_rating || 0) ||
            aTitle.localeCompare(bTitle, 'ko', { sensitivity: 'base', numeric: true })
        }

        if (state.sortBy === 'reviews') {
          return (stats[b.content_id]?.count || b.review_count || 0) - (stats[a.content_id]?.count || a.review_count || 0) ||
            aTitle.localeCompare(bTitle, 'ko', { sensitivity: 'base', numeric: true })
        }

        if (state.sortBy === 'name') {
          return aTitle.localeCompare(bTitle, 'ko', { sensitivity: 'base', numeric: true })
        }

        return aTitle.localeCompare(bTitle, 'ko', { sensitivity: 'base', numeric: true })
      })
    },
    visiblePlaces() {
      return this.filteredPlaces.slice(0, this.visibleCount)
    },
    selectedPlace(state) {
      return state.placeDetails[state.selectedPlaceId] || state.places.find((place) => place.content_id === state.selectedPlaceId)
    },
    currentReviews(state) {
      return state.reviews
        .filter((review) => review.placeId === state.selectedPlaceId)
        .sort((a, b) => b.id - a.id)
    },
  },
  actions: {
    async fetchContentTypes() {
      try {
        const data = await getContentTypes()
        this.contentTypes = data.items ?? []
        const names = this.contentTypes.map((c) => c.name).filter(Boolean)
        this.categories = names.length ? ['전체', ...names] : DEFAULT_CATEGORIES.slice()
      } catch (err) {
        console.warn('fetchContentTypes failed, using default categories', err)
        this.contentTypes = []
        this.categories = DEFAULT_CATEGORIES.slice()
      }
    },

    async loadPlaces() {
      if (this.places.length) return
      this.loading = true
      this.error = ''

      // 먼저 DB 기반 카테고리 불러오기
      await this.fetchContentTypes()

      try {
        const allItems = []
        let page = 1

        while (true) {
          const data = await getPlaces({ page, size: PAGE_SIZE, sort: 'name' })
          if (!data || !Array.isArray(data.items)) {
            throw new Error('Unexpected places response shape')
          }

          allItems.push(...data.items.map(normalizeBackendPlace))

          if (data.total_pages == null || page >= data.total_pages) break
          page += 1
        }

        this.places = allItems

        // 콘텐츠 유형 카운트가 빈 경우(백엔드 응답 누락) places로부터 복구
        if (!this.contentTypes.length) {
          const categories = Array.from(new Set(this.places.map((p) => p.content_type_name).filter(Boolean))).sort()
          this.categories = categories.length ? ['전체', ...categories] : DEFAULT_CATEGORIES.slice()
        }

        this.selectedPlaceId = this.places[0]?.content_id || null
      } catch (err) {
        console.error('travelStore.loadPlaces error:', err)
        this.error = '관광 데이터를 불러오지 못했습니다. 백엔드 연결을 확인해 주세요.'
        this.categories = DEFAULT_CATEGORIES.slice()
      } finally {
        this.loading = false
      }
    },

    selectCategory(category) {
      this.selectedCategory = category
      this.visibleCount = 18
    },

    async selectPlace(id) {
      const contentId = String(id)
      this.selectedPlaceId = contentId
      this.detailLoading = true
      this.detailError = ''
      try {
        const [detail, reviewData] = await Promise.all([
          this.placeDetails[contentId] || getPlaceDetail(contentId),
          getReviews(contentId),
        ])
        this.placeDetails = { ...this.placeDetails, [contentId]: normalizeBackendPlace(detail) }
        this.applyReviewData(contentId, reviewData)
      } catch (error) {
        console.error('travelStore.selectPlace error:', error)
        this.detailError = '장소 상세 정보를 불러오지 못했습니다.'
      } finally {
        this.detailLoading = false
      }
    },

    normalizeReview(item) {
      return { id: item.id, placeId: String(item.place_id), rating: Number(item.rating),
        comment: item.content, author: item.nickname || '익명 여행자',
        createdAt: new Date(item.created_at).toLocaleDateString('ko-KR'),
        updatedAt: item.updated_at ? new Date(item.updated_at).toLocaleDateString('ko-KR') : '',
        likes: Number(item.like_count || 0), liked: Boolean(item.liked) }
    },

    applyReviewData(placeId, data) {
      this.reviews = data.items.map((item) => this.normalizeReview(item))
      this.reviewStats = { ...this.reviewStats, [placeId]: { average: data.average_rating, count: data.review_count } }
      this.likedReviewIds = this.reviews.filter((review) => review.liked).map((review) => review.id)
    },

    async refreshReviews() {
      this.applyReviewData(this.selectedPlaceId, await getReviews(this.selectedPlaceId))
    },

    async updateReview(id, { rating, comment, password }) {
      try { await updateReview(this.selectedPlaceId, id, { rating, content: comment, password }); await this.refreshReviews(); return true }
      catch (error) { window.alert(error.message); return false }
    },

    async toggleReviewLike(reviewId) {
      try { await toggleReviewLike(this.selectedPlaceId, reviewId); await this.refreshReviews() }
      catch (error) { window.alert(error.message) }
    },

    async submitReview({ rating, comment, password }) {
      if (!this.selectedPlace) return
      try { await createReview(this.selectedPlaceId, { nickname: '익명 여행자', rating: Number(rating), content: comment, password }); await this.refreshReviews() }
      catch (error) { window.alert(error.message) }
    },

    async deleteReview(id, password) {
      try { await deleteReview(this.selectedPlaceId, id, password); await this.refreshReviews(); return true }
      catch (error) { window.alert(error.message); return false }
    },
  },
})
