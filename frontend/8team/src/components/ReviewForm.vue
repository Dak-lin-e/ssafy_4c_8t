<script setup>
import { reactive, watch } from 'vue'

const props = defineProps({
  place: Object,
})
const emit = defineEmits(['submit-review'])

const form = reactive({
  rating: 0,
  comment: '',
  password: '',
})
const validation = reactive({ message: '' })
const hoveredRating = reactive({ value: 0 })

watch(
  () => props.place,
  () => {
    form.rating = 0
    form.comment = ''
    form.password = ''
    validation.message = ''
  }
)

const submit = () => {
  validation.message = ''
  if (!form.rating) {
    validation.message = '별점을 선택해 주세요.'
    return
  }
  if (!form.comment.trim()) {
    validation.message = '리뷰 내용을 입력해 주세요.'
    return
  }
  if (form.password.trim().length < 4) {
    validation.message = '비밀번호는 4자 이상 입력해 주세요.'
    return
  }
  emit('submit-review', {
    rating: form.rating,
    comment: form.comment.trim(),
    password: form.password.trim(),
  })
  form.comment = ''
  form.rating = 0
  form.password = ''
}
</script>

<template>
  <section class="review-form-card">
    <h3>{{ place ? `${place.title} 리뷰 남기기` : '리뷰 남기기' }}</h3>

    <div class="field">
      <label id="rating-label">별점 <strong>{{ form.rating }}점</strong></label>
      <div class="star-rating" role="radiogroup" aria-labelledby="rating-label" @mouseleave="hoveredRating.value = 0">
        <button v-for="n in 5" :key="n" type="button" class="star" :class="{ filled: n <= (hoveredRating.value || form.rating) }" role="radio" :aria-checked="form.rating === n" :aria-label="`${n}점`" @mouseenter="hoveredRating.value = n" @focus="hoveredRating.value = n" @blur="hoveredRating.value = 0" @click="form.rating = n">★</button>
      </div>
    </div>

    <div class="field">
      <label>리뷰 내용</label>
      <textarea
        v-model="form.comment"
        rows="5"
        maxlength="2000"
        placeholder="여행 후기를 자유롭게 작성해 주세요."
      />
    </div>
    <div class="field"><label>비밀번호</label><input v-model="form.password" type="password" placeholder="삭제할 때 필요해요" /></div>

    <button type="button" @click="submit">리뷰 등록</button>
    <p v-if="validation.message" class="validation-message" role="alert">{{ validation.message }}</p>
  </section>
</template>

<style scoped>
.review-form-card {
  padding: 1.5rem;
  border-radius: 22px;
  background: white;
  border: 1px solid #e2e8f0;
}
.review-form-card h3 {
  margin: 0 0 1rem;
}
.field {
  margin-bottom: 1rem;
}
.field label {
  display: block;
  margin-bottom: 0.65rem;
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
  color: #0f172a;
}
.review-form-card > button {
  width: 100%;
  background: #1f684b;
  color: white;
  border: none;
  border-radius: 999px;
  padding: 0.95rem 1rem;
  font-weight: 700;
  cursor: pointer;
}
.review-form-card > button:hover {
  background: #174f39;
}
.field label strong{color:#b16d16}.star-rating{display:flex;gap:2px}.star{display:grid;place-items:center;width:40px;height:40px;border:0;border-radius:50%;background:transparent;padding:0;color:#d7ddd9;font-size:2.15rem;line-height:1;cursor:pointer;transition:color .15s,transform .15s,background .15s;text-shadow:0 1px 0 rgba(0,0,0,.05)}.star:hover,.star:focus-visible{background:#fff7df;transform:scale(1.08);outline:none}.star.filled{color:#f2b84b}
.validation-message{margin:-.25rem 0 1rem;color:#b33f32;font-size:.85rem}
</style>
