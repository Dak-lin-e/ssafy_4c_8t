<script setup>
import { computed, reactive, ref } from 'vue'
const props = defineProps({ reviews: Array, likedReviewIds: { type: Array, default: () => [] } })
const emit = defineEmits(['delete-review','update-review','toggle-like'])
const sortBy = ref('latest')
const editingId = ref(null)
const deletingId = ref(null)
const deletePassword = ref('')
const editForm = reactive({ rating: 0, comment: '', password: '' })
const sortedReviews = computed(() => [...props.reviews].sort((a,b) => sortBy.value === 'likes' ? (Number(b.likes||0)-Number(a.likes||0) || b.id-a.id) : b.id-a.id))
const startDelete = (review) => { editingId.value=null; deletingId.value=review.id; deletePassword.value='' }
const cancelDelete = () => { deletingId.value=null; deletePassword.value='' }
const remove = (review) => { if(!deletePassword.value)return; emit('delete-review',{ id:review.id,password:deletePassword.value,onComplete:(success)=>{if(success)cancelDelete()} }) }
const startEdit = (review) => { deletingId.value=null; deletePassword.value=''; editingId.value=review.id; editForm.rating=Number(review.rating); editForm.comment=review.comment; editForm.password='' }
const cancelEdit = () => { editingId.value=null; editForm.password='' }
const saveEdit = (review) => { if(!editForm.rating||!editForm.comment.trim()||!editForm.password)return; emit('update-review',{ id:review.id,rating:editForm.rating,comment:editForm.comment.trim(),password:editForm.password,onComplete:(success)=>{if(success)cancelEdit()} }) }
</script>
<template>
  <section class="review-list-card">
    <div class="list-heading"><div><h3>익명 리뷰</h3><span>{{ reviews.length }}개</span></div><div class="sort-tabs"><button :class="{active:sortBy==='latest'}" @click="sortBy='latest'">최신순</button><button :class="{active:sortBy==='likes'}" @click="sortBy='likes'">좋아요순</button></div></div>
    <div v-if="!reviews.length" class="empty">아직 등록된 리뷰가 없습니다.</div>
    <article v-for="review in sortedReviews" :key="review.id" class="review-item">
      <div class="review-top"><strong>{{ review.author }}</strong><span>{{ review.updatedAt ? `${review.updatedAt} 수정` : review.createdAt }}</span></div>
      <template v-if="editingId===review.id">
        <div class="edit-stars" aria-label="수정할 별점"><button v-for="n in 5" :key="n" :class="{filled:n<=editForm.rating}" :aria-label="`${n}점`" @click="editForm.rating=n">★</button><b>{{ editForm.rating }}점</b></div>
        <textarea v-model="editForm.comment" rows="4" aria-label="리뷰 내용 수정" />
        <input v-model="editForm.password" type="password" placeholder="작성 시 비밀번호" aria-label="리뷰 비밀번호" @keyup.enter="saveEdit(review)" />
        <div class="edit-actions"><button @click="cancelEdit">취소</button><button class="save" @click="saveEdit(review)">수정 저장</button></div>
      </template>
      <template v-else>
        <div class="review-rating"><span v-for="n in 5" :key="n" :class="{empty:n>review.rating}">★</span><b>{{ review.rating }}.0</b></div>
        <p class="review-text">{{ review.comment }}</p>
        <div class="review-actions"><button class="like" :class="{liked:likedReviewIds.includes(review.id)}" @click="emit('toggle-like',review.id)"><span>{{ likedReviewIds.includes(review.id) ? '♥' : '♡' }}</span> 좋아요 <b>{{ review.likes||0 }}</b></button><div><button class="edit" @click="startEdit(review)"><span>✎</span> 수정</button><button class="delete" @click="startDelete(review)">삭제</button></div></div>
        <div v-if="deletingId===review.id" class="delete-confirm"><p>이 리뷰를 삭제할까요? 삭제 후에는 복구할 수 없어요.</p><input v-model="deletePassword" type="password" placeholder="작성 시 비밀번호" aria-label="삭제 비밀번호" autofocus @keyup.enter="remove(review)" /><div><button @click="cancelDelete">취소</button><button class="confirm-delete" :disabled="!deletePassword" @click="remove(review)">삭제 확인</button></div></div>
      </template>
    </article>
  </section>
</template>
<style scoped>
.review-list-card{padding:1.5rem;border-radius:22px;background:#fff;border:1px solid #e2e8f0}.list-heading,.list-heading>div,.review-top,.review-actions,.edit-actions{display:flex;align-items:center;justify-content:space-between;gap:10px}.list-heading{margin-bottom:8px}.list-heading h3{margin:0}.list-heading>div>span{color:#86928c;font-size:.8rem}.sort-tabs{padding:3px;background:#eef3f0;border-radius:99px}.sort-tabs button{border:0;border-radius:99px;background:transparent;padding:6px 10px;color:#75827b;font-size:.75rem;cursor:pointer}.sort-tabs button.active{background:#fff;color:#1f684b;font-weight:750;box-shadow:0 2px 7px rgba(35,70,53,.1)}.review-item{border-top:1px solid #e7ece9;padding:17px 0}.review-top{font-size:.82rem;color:#718078}.review-top strong{color:#30443a}.review-rating{display:flex;align-items:center;gap:2px;margin-top:10px;color:#f2b84b}.review-rating .empty{color:#dce2de}.review-rating b{margin-left:5px;color:#5c6962;font-size:.78rem}.review-text{margin:10px 0 14px;line-height:1.7;white-space:pre-wrap}.review-actions button,.edit-actions button{border:0;background:transparent;color:#7d8983;font-size:.76rem;cursor:pointer}.review-actions>div{display:flex;gap:4px}.review-actions .like{padding:7px 10px;border-radius:99px;background:#f2f5f3}.review-actions .like span{color:#aeb8b3}.review-actions .like.liked{background:#fff0ee;color:#b94e43}.review-actions .like.liked span{color:#df6257}textarea,input{width:100%;margin-top:10px;border:1px solid #ccd8d1;border-radius:12px;padding:11px;font:inherit}textarea{resize:vertical}.edit-stars{display:flex;align-items:center;margin-top:12px}.edit-stars button{border:0;background:transparent;padding:0 2px;color:#dce2de;font-size:1.45rem;cursor:pointer}.edit-stars button.filled{color:#f2b84b}.edit-stars b{margin-left:7px;color:#856022;font-size:.78rem}.edit-actions{justify-content:flex-end;margin-top:10px}.edit-actions .save{border-radius:99px;background:#1f684b;color:#fff;padding:8px 13px}.empty{color:#64748b;line-height:1.7;padding:16px 0}@media(max-width:500px){.list-heading{align-items:flex-start}.review-list-card{padding:1.25rem}}
</style>
<style scoped>
.delete-confirm{margin-top:12px;padding:13px;border:1px solid #f0d5d1;border-radius:14px;background:#fff8f7}.delete-confirm p{margin:0;color:#8a5650;font-size:.78rem;line-height:1.5}.delete-confirm input{margin-top:9px;background:#fff;border-color:#e6c9c4}.delete-confirm>div{display:flex;justify-content:flex-end;gap:6px;margin-top:9px}.delete-confirm button{min-height:34px;border:1px solid #dce5e0;border-radius:99px;background:#fff;padding:7px 13px;color:#6f7b75;font-size:.76rem;font-weight:700;cursor:pointer}.delete-confirm .confirm-delete{border-color:#c85d52;background:#c85d52;color:#fff}.delete-confirm .confirm-delete:hover{background:#ae483f}.delete-confirm .confirm-delete:disabled{border-color:#d9c8c5;background:#d9c8c5;cursor:not-allowed}
</style>
<style scoped>
.sort-tabs{padding:4px}.sort-tabs button{min-height:30px;padding:6px 12px;font-weight:650;transition:.18s}.sort-tabs button:hover{color:#1f684b}.sort-tabs button.active{font-weight:800;box-shadow:0 3px 10px rgba(35,70,53,.11)}.review-actions button,.edit-actions button{min-height:34px;border:1px solid transparent;border-radius:99px;padding:7px 11px;font-weight:700;transition:background .18s,color .18s,border-color .18s,transform .18s}.review-actions button:hover,.edit-actions button:hover{transform:translateY(-1px)}.review-actions .like{border-color:#e6ded0;background:#fbf7ee;color:#6f6657}.review-actions .like span{color:#b5904d;font-size:.95rem}.review-actions .like b{font-size:.72rem}.review-actions .like:hover{border-color:#dbc99e;background:#fff8e5}.review-actions .like.liked{border-color:#f0ccc7}.review-actions .edit{background:#edf5f0;color:#28684d}.review-actions .edit:hover{background:#dfeee5}.review-actions .delete{color:#87928c}.review-actions .delete:hover{background:#fff0ee;color:#bd5147}.edit-stars button{display:grid;place-items:center;width:34px;height:34px;border-radius:50%;padding:0;transition:.15s}.edit-stars button:hover,.edit-stars button:focus-visible{background:#fff7df;transform:scale(1.08);outline:none}.edit-actions .save{border-color:#1f684b;padding:8px 15px}.edit-actions button:not(.save){border-color:#dce5e0;background:#fff}@media(max-width:500px){.review-actions{align-items:flex-end}.review-actions>div{flex-direction:column}.review-actions .edit,.review-actions .delete{min-height:30px;padding:5px 10px}}
</style>
