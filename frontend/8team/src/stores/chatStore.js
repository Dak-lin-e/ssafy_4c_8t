import { defineStore } from 'pinia'

export const useChatStore = defineStore('chat', {
  state: () => ({ messages: [{ role: 'assistant', text: '안녕하세요! 여행 기간, 동행, 관심사를 알려주시면 광주·전라 여행 일정을 추천해 드릴게요.' }], loading: false }),
  actions: {
    async ask(question, places) {
      this.messages.push({ role: 'user', text: question }); this.loading = true
      try {
        const response = await fetch(`${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'}/api/chat`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ message: question }) })
        if (!response.ok) throw new Error()
        const data = await response.json(); this.messages.push({ role: 'assistant', text: data.answer || data.message })
      } catch {
        const keywords = question.toLowerCase()
        const category = keywords.includes('맛집') || keywords.includes('음식') ? '음식점' : keywords.includes('숙소') || keywords.includes('호텔') ? '숙박' : keywords.includes('축제') ? '축제·행사' : '관광지'
        const picks = places.filter((p) => p.content_type_name === category && p.image_url).slice(0, 3)
        this.messages.push({ role: 'assistant', text: picks.length ? `${category} 추천이에요: ${picks.map((p) => p.title).join(', ')}. 백엔드 연결 전에는 실제 관광 데이터 기반 간단 추천으로 동작합니다.` : '원하는 지역, 일정과 취향을 조금 더 자세히 알려주세요.' })
      } finally { this.loading = false }
    },
  },
})
