<script setup>
import { nextTick, ref, watch } from 'vue'

const props = defineProps({
  messages: { type: Array, default: () => [] },
  loading: Boolean,
  error: { type: String, default: '' },
})

const emit = defineEmits(['ask', 'clear'])
const question = ref('')
const history = ref(null)

const send = () => {
  const value = question.value.trim()
  if (!value || props.loading) return
  emit('ask', value)
  question.value = ''
}

watch(
  () => [props.messages.length, props.loading],
  async () => {
    await nextTick()
    history.value?.scrollTo({ top: history.value.scrollHeight, behavior: 'smooth' })
  },
)
</script>

<template>
  <section class="chatbot-panel-card">
    <div class="chat-title">
      <h3>여행 추천 챗봇</h3>
      <button type="button" aria-label="대화 내용 지우기" @click="emit('clear')">새 대화</button>
    </div>
    <div ref="history" class="chat-history" aria-live="polite">
      <div v-for="(message, index) in messages" :key="index" :class="['chat-row', message.role]">
        <span>{{ message.text }}</span>
        <div v-if="message.itinerary?.length" class="itinerary">
          <article v-for="item in message.itinerary" :key="item.place.content_id">
            <b>{{ item.time_label }} · {{ item.place.title }}</b>
            <small>{{ item.place.address || item.reason }}</small>
          </article>
        </div>
      </div>
      <div v-if="loading" class="chat-row assistant typing">여행 정보를 살펴보는 중<span>···</span></div>
    </div>
    <p v-if="error" class="chat-error">{{ error }}</p>
    <form class="chat-input" @submit.prevent="send">
      <input v-model="question" maxlength="500" aria-label="여행 질문" placeholder="예: 광주 맛집과 문화시설을 추천해 줘" />
      <button type="submit" :disabled="loading || !question.trim()">전송</button>
    </form>
  </section>
</template>

<style scoped>
.chatbot-panel-card{padding:1rem;border-radius:18px;border:1px solid #e2e8f0;background:white}.chat-title{display:flex;align-items:center;justify-content:space-between;margin-bottom:.8rem}.chat-title h3{margin:0;font-size:1rem}.chat-title button{border:0;background:transparent;color:#527264;font-size:.75rem;cursor:pointer}.chat-history{display:grid;gap:.75rem;margin-bottom:1rem;max-height:360px;overflow-y:auto;overscroll-behavior:contain;scrollbar-gutter:stable}.chat-row{max-width:88%;padding:.85rem 1rem;border-radius:16px;line-height:1.5;white-space:pre-line}.chat-row.assistant{background:#e9f3ed;color:#0f172a;justify-self:start}.chat-row.user{background:#1f684b;color:white;justify-self:end}.typing{color:#63746b;font-size:.85rem}.itinerary{display:grid;gap:.45rem;margin-top:.75rem}.itinerary article{display:grid;padding-top:.45rem;border-top:1px solid rgba(31,104,75,.14)}.itinerary small{margin-top:.15rem;color:#627168}.chat-error{margin:-.35rem 0 .65rem;color:#a23b2a;font-size:.78rem}.chat-input{display:flex;gap:.6rem}.chat-input input{min-width:0;flex:1;border:1px solid #cbd5e1;padding:.8rem .9rem;border-radius:999px;outline:none}.chat-input input:focus{border-color:#1f684b;box-shadow:0 0 0 3px rgba(31,104,75,.1)}.chat-input button{min-width:64px;border:0;background:#1f684b;color:white;padding:0 1rem;border-radius:999px;cursor:pointer}.chat-input button:disabled{opacity:.45;cursor:not-allowed}
</style>
