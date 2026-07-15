import { defineStore } from 'pinia'

const datasets = [
  ['관광지', '광주_전라권_관광지.json'], ['레포츠', '광주_전라권_레포츠.json'],
  ['문화시설', '광주_전라권_문화시설.json'], ['쇼핑', '광주_전라권_쇼핑.json'],
  ['숙박', '광주_전라권_숙박.json'], ['여행코스', '광주_전라권_여행코스.json'],
  ['음식점', '광주_전라권_음식점.json'], ['축제·행사', '광주_전라권_축제공연행사.json'],
]

const savedReviews = () => {
  try { return JSON.parse(localStorage.getItem('localhub-reviews')) || [] } catch { return [] }
}

export const useTravelStore = defineStore('travel', {
  state: () => ({ categories: ['전체', ...datasets.map(([name]) => name)], selectedCategory: '전체', searchQuery: '', sortBy: 'name', places: [], reviews: savedReviews(), selectedPlaceId: null, loading: false, error: '', visibleCount: 18 }),
  getters: {
    statsByPlace(state) {
      const stats = {}
      state.reviews.forEach(({ placeId, rating }) => {
        if (!stats[placeId]) stats[placeId] = { total: 0, count: 0, average: 0 }
        stats[placeId].total += Number(rating); stats[placeId].count += 1
      })
      Object.values(stats).forEach((item) => { item.average = item.total / item.count })
      return stats
    },
    filteredPlaces(state) {
      const query = state.searchQuery.trim().toLowerCase()
      const result = state.places.filter((place) => (state.selectedCategory === '전체' || place.category === state.selectedCategory) && (!query || `${place.title} ${place.addr1}`.toLowerCase().includes(query)))
      const stats = this.statsByPlace
      return result.sort((a, b) => {
        if (state.sortBy === 'rating') return (stats[b.contentid]?.average || 0) - (stats[a.contentid]?.average || 0) || a.title.localeCompare(b.title, 'ko')
        if (state.sortBy === 'reviews') return (stats[b.contentid]?.count || 0) - (stats[a.contentid]?.count || 0) || a.title.localeCompare(b.title, 'ko')
        return a.title.localeCompare(b.title, 'ko')
      })
    },
    visiblePlaces() { return this.filteredPlaces.slice(0, this.visibleCount) },
    selectedPlace(state) { return state.places.find((place) => place.contentid === state.selectedPlaceId) },
    currentReviews(state) { return state.reviews.filter((review) => review.placeId === state.selectedPlaceId).sort((a, b) => b.id - a.id) },
  },
  actions: {
    async loadPlaces() {
      if (this.places.length) return
      this.loading = true
      try {
        const results = await Promise.all(datasets.map(async ([category, file]) => {
          const response = await fetch(`${import.meta.env.BASE_URL}data/${file}`)
          if (!response.ok) throw new Error(file)
          const data = await response.json()
          return data.items.map((item) => ({ ...item, category }))
        }))
        this.places = results.flat()
        this.selectedPlaceId = this.places[0]?.contentid || null
      } catch { this.error = '관광 데이터를 불러오지 못했습니다. 잠시 후 다시 시도해 주세요.' }
      finally { this.loading = false }
    },
    selectCategory(category) { this.selectedCategory = category; this.visibleCount = 18 },
    selectPlace(id) { this.selectedPlaceId = id },
    saveReviews() { localStorage.setItem('localhub-reviews', JSON.stringify(this.reviews)) },
    submitReview({ rating, comment, password }) {
      if (!this.selectedPlace) return
      this.reviews.unshift({ id: Date.now(), placeId: this.selectedPlaceId, placeName: this.selectedPlace.title, rating: Number(rating), comment, password, author: '익명 여행자', createdAt: new Date().toLocaleDateString('ko-KR') })
      this.saveReviews()
    },
    deleteReview(id, password) {
      const review = this.reviews.find((item) => item.id === id)
      if (!review || review.password !== password) { window.alert('비밀번호가 일치하지 않습니다.'); return false }
      this.reviews = this.reviews.filter((item) => item.id !== id); this.saveReviews(); return true
    },
  },
})
