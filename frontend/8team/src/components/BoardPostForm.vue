<script setup>
import { reactive, watch } from 'vue'

const props = defineProps({
  post: Object,
})
const emit = defineEmits(['submit-post'])

const form = reactive({
  title: '',
  content: '',
  password: '',
})

watch(
  () => props.post,
  (post) => {
    if (post) {
      form.title = post.title
      form.content = post.content
      form.password = ''
    } else {
      form.title = ''
      form.content = ''
      form.password = ''
    }
  },
  { immediate: true }
)

const submit = () => {
  if (!form.title.trim() || !form.content.trim() || !form.password.trim()) return
  emit('submit-post', {
    title: form.title.trim(),
    content: form.content.trim(),
    password: form.password.trim(),
  })
  if (!props.post) {
    form.title = ''
    form.content = ''
    form.password = ''
  }
}
</script>

<template>
  <section class="board-form-card">
    <h3>{{ post ? '게시글 수정' : '새 게시글 작성' }}</h3>

    <div class="field">
      <label>제목</label>
      <input v-model="form.title" />
    </div>

    <div class="field">
      <label>내용</label>
      <textarea rows="6" v-model="form.content" />
    </div>

    <div class="field">
      <label>비밀번호</label>
      <input type="password" v-model="form.password" placeholder="수정/삭제 시 필요합니다" />
    </div>

    <button type="button" @click="submit">
      {{ post ? '게시글 수정 저장' : '게시글 등록' }}
    </button>
  </section>
</template>

<style scoped>
.board-form-card {
  padding: 1.5rem;
  border-radius: 22px;
  background: white;
  border: 1px solid #e2e8f0;
}
.board-form-card h3 {
  margin: 0 0 1rem;
}
.field {
  margin-bottom: 1rem;
}
.field label {
  display: block;
  margin-bottom: 0.55rem;
  font-weight: 600;
  color: #1e293b;
}
input,
textarea {
  width: 100%;
  border: 1px solid #cbd5e1;
  border-radius: 16px;
  padding: 0.95rem 1rem;
  font-size: 0.96rem;
}
button {
  width: 100%;
  background: #4f8af8;
  color: white;
  border: none;
  border-radius: 999px;
  padding: 0.95rem 1rem;
  cursor: pointer;
}
button:hover {
  background: #3b72e4;
}
</style>
