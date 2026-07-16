import { defineStore } from 'pinia'

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || 'https://ssafy-4c-8t.onrender.com'
).replace(/\/$/, '')
const REQUEST_TIMEOUT_MS = 25_000
const createSessionId = () => crypto.randomUUID()
const savedSessionId = () => {
  const value = localStorage.getItem('localhub-chat-session') || createSessionId()
  localStorage.setItem('localhub-chat-session', value)
  return value
}
const INITIAL_MESSAGE = {
  role: 'assistant',
  text: '안녕하세요! 지역과 관심사(맛집, 문화, 숙소 등)를 알려주시면 광주·전라 여행 코스를 추천해 드릴게요.',
}

export const useChatStore = defineStore('chat', {
  state: () => ({ sessionId: savedSessionId(), messages: [{ ...INITIAL_MESSAGE }], loading: false, error: '' }),
  actions: {
    async ask(question) {
      const message = question?.trim()
      if (!message || this.loading) return

      this.messages.push({ role: 'user', text: message })
      this.loading = true
      this.error = ''
      const controller = new AbortController()
      const timeoutId = window.setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS)

      try {
        const response = await fetch(`${API_BASE_URL}/api/v1/chat`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ session_id: this.sessionId, message }),
          signal: controller.signal,
        })
        const data = await response.json().catch(() => ({}))
        if (!response.ok) throw new Error(data.detail || '챗봇 요청에 실패했습니다.')
        this.messages.push({
          role: 'assistant',
          text: data.answer || '추천 결과를 만들지 못했어요. 다른 조건으로 다시 질문해 주세요.',
          itinerary: data.itinerary || [],
        })
      } catch (error) {
        this.error = error?.name === 'AbortError'
          ? '응답 시간이 초과되었습니다. 잠시 후 다시 시도해 주세요.'
          : error.message || '챗봇 연결을 확인해 주세요.'
        this.messages.push({ role: 'assistant', text: '지금은 추천 서버에 연결할 수 없어요. 잠시 후 다시 질문해 주세요.' })
      } finally {
        window.clearTimeout(timeoutId)
        this.loading = false
      }
    },
    async clearMessages() {
      const oldSessionId = this.sessionId
      this.sessionId = createSessionId()
      localStorage.setItem('localhub-chat-session', this.sessionId)
      this.messages = [{ ...INITIAL_MESSAGE }]
      this.error = ''
      try {
        await fetch(`${API_BASE_URL}/api/v1/chat/${encodeURIComponent(oldSessionId)}`, { method: 'DELETE' })
      } catch (error) {
        console.warn('이전 대화 기억 삭제에 실패했습니다.', error)
      }
    },
  },
})
