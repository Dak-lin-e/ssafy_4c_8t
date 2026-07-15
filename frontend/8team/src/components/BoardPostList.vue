<script setup>
defineProps({
  posts: Array,
})
const emit = defineEmits(['edit-post', 'delete-post'])

const requestDelete = (post) => {
  const password = window.prompt('삭제할 게시글 비밀번호를 입력하세요.')
  if (!password) return
  emit('delete-post', { ...post, password })
}
</script>

<template>
  <section class="board-list-card">
    <h3>게시글 목록</h3>

    <div v-if="!posts.length" class="empty">등록된 게시글이 없습니다.</div>

    <article v-for="post in posts" :key="post.id" class="board-post">
      <div class="post-top">
        <strong>{{ post.title }}</strong>
        <span>{{ post.createdAt }}</span>
      </div>
      <p>{{ post.content }}</p>
      <div class="post-actions">
        <button type="button" @click="$emit('edit-post', post)">수정</button>
        <button type="button" @click="requestDelete(post)">삭제</button>
      </div>
    </article>
  </section>
</template>

<style scoped>
.board-list-card {
  padding: 1.5rem;
  border-radius: 22px;
  background: white;
  border: 1px solid #e2e8f0;
}
.board-list-card h3 {
  margin: 0 0 1rem;
}
.board-post {
  border-top: 1px solid #e2e8f0;
  padding: 1rem 0;
}
.board-post:first-of-type {
  border-top: none;
}
.post-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
  color: #334155;
  margin-bottom: 0.75rem;
}
.post-actions {
  display: flex;
  gap: 0.75rem;
  flex-wrap: wrap;
}
.post-actions button {
  border: 1px solid #cbd5e1;
  background: white;
  color: #334155;
  padding: 0.65rem 1rem;
  border-radius: 999px;
  cursor: pointer;
}
.post-actions button:hover {
  background: #eff6ff;
}
.empty {
  color: #64748b;
}
</style>
