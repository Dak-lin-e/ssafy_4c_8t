export const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || 'https://ssafy-4c-8t.onrender.com'
).replace(/\/$/, '')

export async function apiRequest(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: { Accept: 'application/json', ...options.headers },
    ...options,
  })

  if (!response.ok) {
    let message = `요청에 실패했습니다. (${response.status})`
    try {
      const body = await response.json()
      if (typeof body.detail === 'string') {
        message = body.detail
      } else if (Array.isArray(body.detail) && body.detail.length) {
        const fields = { password: '비밀번호', content: '리뷰 내용', rating: '별점', nickname: '닉네임' }
        const issue = body.detail[0]
        const field = fields[issue.loc?.at(-1)] || '입력값'
        message = `${field}을(를) 확인해 주세요. ${issue.msg || ''}`.trim()
      }
    } catch { /* 응답 본문이 JSON이 아닌 경우 기본 메시지를 사용합니다. */ }
    throw new Error(message)
  }

  if (response.status === 204) return null
  return response.json()
}
