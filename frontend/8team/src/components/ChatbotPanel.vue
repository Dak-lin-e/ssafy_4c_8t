<script setup>
import { ref } from 'vue'

defineProps({
  messages: Array,
  loading: Boolean,
})

const emit = defineEmits(['ask'])
const question = ref('')

const send = () => {
  if (!question.value.trim()) return
  emit('ask', question.value.trim())
  question.value = ''
}
</script>

<template>
  <section class="chatbot-panel-card">
    <h3>여행 추천 챗봇</h3>
    <div class="chat-history">
      <div
        v-for="(message, index) in messages"
        :key="index"
        :class="['chat-row', message.role]"
      >
        <span>{{ message.text }}</span>
      </div>
    </div>
    <p v-if="loading" class="typing">여행 정보를 살펴보는 중…</p>
    <div class="chat-input">
      <input
        v-model="question"
        placeholder="예: 광주 음식점 추천해줘"
        @keyup.enter="send"
      />
      <button type="button" :disabled="loading" @click="send">전송</button>
    </div>
  </section>
</template>

<style scoped>
.chatbot-panel-card {
  padding: 1rem;
  border-radius: 18px;
  border: 1px solid #e2e8f0;
  background: white;
}
.typing{font-size:.85rem;color:#6b7a72}
.chat-history {
  display: grid;
  gap: 0.75rem;
  margin-bottom: 1rem;
  max-height: 360px;
  overflow-y: auto;
  overscroll-behavior: contain;
  scrollbar-gutter: stable;
}
.chat-row {
  padding: 0.95rem 1rem;
  border-radius: 16px;
  line-height: 1.5;
}
.chat-row.assistant {
  background: #e9f3ed;
  color: #0f172a;
  align-self: flex-start;
}
.chat-row.user {
  background: #1f684b;
  color: white;
  color: #0f172a;
  align-self: flex-end;
}
.chat-input {
  display: flex;
  gap: 0.75rem;
}
.chat-input input {
  flex: 1;
  border: 1px solid #cbd5e1;
  padding: 0.9rem 1rem;
  border-radius: 999px;
}
.chat-input button {
  border: none;
  background: #1f684b;
  color: white;
  padding: 0 1.25rem;
  border-radius: 999px;
  cursor: pointer;
  white-space: nowrap;
  min-width: 70px;
}
</style>
