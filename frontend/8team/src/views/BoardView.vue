<script setup>
import { computed, ref } from 'vue'
import { useBoardStore } from '@/stores/boardStore'
import BoardPostForm from '@/components/BoardPostForm.vue'
import BoardPostList from '@/components/BoardPostList.vue'
import AttributionFooter from '@/components/AttributionFooter.vue'
const board = useBoardStore(); const selected = ref(null); const query = ref('')
const posts = computed(() => board.posts.filter((p) => `${p.title} ${p.content}`.toLowerCase().includes(query.value.toLowerCase())))
const submit = (data) => { const done = selected.value ? board.updatePost(selected.value.id, data) : board.addPost(data); if (done) selected.value = null }
</script>
<template>
  <section class="board-hero"><p>LOCAL STORIES</p><h1>여행의 순간을<br>가볍게 나눠보세요.</h1><span>회원가입 없이 익명으로 남기는 솔직한 광주·전라 여행 이야기</span></section>
  <section class="board-tools"><div><h2>익명 여행 커뮤니티</h2><p>{{ board.posts.length }}개의 이야기가 있어요</p></div><label>⌕ <input v-model="query" placeholder="제목과 내용 검색" /></label></section>
  <section class="board-layout"><BoardPostForm :post="selected" @submit-post="submit" /><BoardPostList :posts="posts" @edit-post="selected=$event" @delete-post="board.deletePost" /></section>
  <AttributionFooter />
</template>
<style scoped>
.board-hero{border-radius:28px;background:#f1e9dc;padding:65px 7%;margin-bottom:55px}.board-hero>p{color:#9a633d;font-size:.72rem;letter-spacing:.2em;font-weight:800}.board-hero h1{font:700 clamp(2.5rem,5vw,4.2rem)/1.1 Georgia,'Noto Serif KR',serif;margin:12px 0;color:#3e3026}.board-hero span{color:#7b6b60}.board-tools{display:flex;justify-content:space-between;align-items:end;margin-bottom:20px}.board-tools h2{font:700 2rem Georgia;margin:0 0 5px}.board-tools p{color:#7b8881}.board-tools label{border-bottom:1px solid #aeb9b3;padding:8px}.board-tools input{border:0;outline:0;background:transparent;padding:5px}.board-layout{display:grid;grid-template-columns:.85fr 1.15fr;gap:25px;align-items:start}@media(max-width:800px){.board-layout{grid-template-columns:1fr}.board-tools{display:block}.board-tools label{display:block;margin-top:18px}}
</style>
