import { defineStore } from 'pinia'

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
const REQUEST_TIMEOUT_MS = 25_000

const INITIAL_MESSAGE = {
  role: 'assistant',
  text: '안녕하세요! 여행 기간, 동행, 관심사를 알려주시면 광주·전라 여행 일정을 추천해 드릴게요.',
}

export const useChatStore = defineStore('chat', {
  state: () => ({
    messages: [INITIAL_MESSAGE],
    loading: false,
    error: null,
  }),

  actions: {
    async ask(question, places = []) {
      const trimmedQuestion = question?.trim()

      // 질문이 비어 있거나 응답 대기 중이면 실행하지 않습니다.
      if (!trimmedQuestion || this.loading) {
        return
      }

      this.messages.push({
        role: 'user',
        text: trimmedQuestion,
      })

      this.loading = true
      this.error = null
      let timeoutId

      try {
        const controller = new AbortController()
        timeoutId = window.setTimeout(
          () => controller.abort(),
          REQUEST_TIMEOUT_MS,
        )

        const response = await fetch(`${API_BASE_URL}/api/v1/chat`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            message: trimmedQuestion,
          }),
          signal: controller.signal,
        })

        if (!response.ok) {
          let errorMessage = '챗봇 서버 요청에 실패했습니다.'

          try {
            const errorData = await response.json()

            errorMessage =
              errorData.detail ||
              errorData.message ||
              errorMessage
          } catch {
            // 응답이 JSON 형식이 아니면 기본 오류 메시지를 사용합니다.
          }

          throw new Error(errorMessage)
        }

        const data = await response.json()

        const answer =
          data.answer ||
          data.message ||
          '챗봇 응답을 가져오지 못했습니다.'

        this.messages.push({
          role: 'assistant',
          text: answer,
        })
      } catch (error) {
        console.error('챗봇 API 요청 오류:', error)

        this.error =
          error instanceof DOMException && error.name === 'AbortError'
            ? '챗봇 응답 시간이 초과되었습니다. 잠시 후 다시 시도해주세요.'
            : error instanceof Error
            ? error.message
            : '챗봇 요청 중 오류가 발생했습니다.'

        this.addFallbackResponse(trimmedQuestion, places)
      } finally {
        if (timeoutId) {
          window.clearTimeout(timeoutId)
        }

        this.loading = false
      }
    },

    addFallbackResponse(question, places = []) {
      const keywords = question.toLowerCase()

      let category = '관광지'

      if (
        keywords.includes('맛집') ||
        keywords.includes('음식') ||
        keywords.includes('식당') ||
        keywords.includes('먹거리')
      ) {
        category = '음식점'
      } else if (
        keywords.includes('숙소') ||
        keywords.includes('호텔') ||
        keywords.includes('펜션')
      ) {
        category = '숙박'
      } else if (
        keywords.includes('축제') ||
        keywords.includes('행사') ||
        keywords.includes('공연')
      ) {
        category = '축제·행사'
      }

      // places가 배열이 아닌 경우 빈 배열로 처리합니다.
      const safePlaces = Array.isArray(places) ? places : []

      const picks = safePlaces
        .filter(
          (place) =>
            place.category === category &&
            place.firstimage,
        )
        .slice(0, 3)

      const fallbackText = picks.length
        ? `${category} 추천이에요: ${picks
            .map((place) => place.title)
            .join(', ')}. 현재 챗봇 서버에 연결할 수 없어 관광 데이터 기반으로 안내했습니다.`
        : '현재 챗봇 서버에 연결할 수 없습니다. 원하는 지역, 일정과 취향을 조금 더 자세히 알려주세요.'

      this.messages.push({
        role: 'assistant',
        text: fallbackText,
      })
    },

    clearMessages() {
      this.messages = [
        {
          ...INITIAL_MESSAGE,
        },
      ]

      this.error = null
      this.loading = false
    },
  },
})
