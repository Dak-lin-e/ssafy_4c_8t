<script setup>
defineProps({
  reviews: Array,
})
const emit = defineEmits(['delete-review'])
const remove = (review) => {
  const password = window.prompt('리뷰 비밀번호를 입력하세요.')
  if (password) emit('delete-review', review.id, password)
}
</script>

<template>
  <section class="review-list-card">
    <h3>최신 익명 리뷰</h3>

    <div v-if="!reviews.length" class="empty">
      아직 등록된 리뷰가 없습니다.
    </div>

    <article v-for="review in reviews" :key="review.id" class="review-item">
      <div class="review-top">
        <strong>{{ review.author }}</strong>
        <span>{{ review.createdAt }}</span>
      </div>
      <p class="review-place">{{ review.placeName }}</p>
      <p class="review-text">{{ review.comment }}</p>
      <div class="review-rating">⭐ {{ review.rating }} / 5</div>
      <button class="delete" type="button" @click="remove(review)">삭제</button>
    </article>
  </section>
</template>

<style scoped>
.review-list-card {
  padding: 1.5rem;
  border-radius: 22px;
  background: white;
  border: 1px solid #e2e8f0;
}
.review-list-card h3 {
  margin: 0 0 1rem;
}
.review-item {
  border-top: 1px solid #e2e8f0;
  padding: 1rem 0;
}
.review-item:first-of-type {
  border-top: none;
}
.review-top {
  display: flex;
  justify-content: space-between;
  gap: 1rem;
  font-size: 0.95rem;
  margin-bottom: 0.55rem;
  color: #334155;
}
.review-place {
  margin: 0 0 0.75rem;
  color: #64748b;
}
.review-text {
  margin: 0 0 0.75rem;
  line-height: 1.75;
}
.review-rating {
  color: #0f172a;
  font-weight: 700;
}
.empty {
  color: #64748b;
  line-height: 1.7;
}
.delete{border:0;background:transparent;color:#89958e;text-decoration:underline;cursor:pointer;padding:6px 0}
</style>
