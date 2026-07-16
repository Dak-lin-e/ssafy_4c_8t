<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useTravelStore } from '@/stores/travelStore'
import { useChatStore } from '@/stores/chatStore'
import TravelPlaceCard from '@/components/TravelPlaceCard.vue'
import ReviewForm from '@/components/ReviewForm.vue'
import ReviewList from '@/components/ReviewList.vue'
import ChatbotPanel from '@/components/ChatbotPanel.vue'
import AttributionFooter from '@/components/AttributionFooter.vue'
import WeatherWidget from '@/components/WeatherWidget.vue'

const travel = useTravelStore(); const chat = useChatStore()
const selected = computed(() => travel.selectedPlace)
const reviewOpen = ref(false)
const plannerOpen = ref(window.matchMedia('(min-width: 721px)').matches)
const openReviews = (id) => { travel.selectPlace(id); reviewOpen.value = true }
const closeReviews = () => { reviewOpen.value = false }
const unlockBodyScroll = () => {
  if (!document.body.classList.contains('modal-scroll-locked')) return
  document.body.classList.remove('modal-scroll-locked')
}
watch(reviewOpen, (isOpen) => {
  if (isOpen) {
    document.body.classList.add('modal-scroll-locked')
  } else unlockBodyScroll()
})
const handleKey = (event) => { if (event.key === 'Escape') { closeReviews(); plannerOpen.value = false } }
onMounted(() => { travel.loadPlaces(); window.addEventListener('keydown', handleKey) })
onUnmounted(() => { window.removeEventListener('keydown', handleKey); unlockBodyScroll() })
const ask = (question) => chat.ask(question)
const updateReview = async (payload) => payload.onComplete(await travel.updateReview(payload.id, payload))
const deleteReview = async (payload) => payload.onComplete(await travel.deleteReview(payload.id, payload.password))
</script>

<template>
  <section class="hero">
    <div><p class="eyebrow">DISCOVER YOUR LOCAL</p><h1>가까이에서 만나는<br><em>새로운 여행</em></h1><p class="hero-copy">광주·전라의 숨은 명소부터 현지인의 솔직한 이야기까지.<br>당신만의 특별한 여정을 시작해 보세요.</p></div>
    <div class="hero-art"><div class="sun"></div><span class="hill hill-one"></span><span class="hill hill-two"></span><span class="pin">●</span><p>1,393<small>개의 로컬 스폿</small></p></div>
  </section>

  <WeatherWidget />

  <section id="places" class="section-head"><div><span>EXPLORE</span><h2>어디로 떠나볼까요?</h2></div><p>한국관광공사의 검증된 광주·전라 여행 정보를 만나보세요.</p></section>
  <div class="toolbar">
    <div class="categories"><button v-for="category in travel.categories" :key="category" :class="{active:travel.selectedCategory===category}" @click="travel.selectCategory(category)">{{ category }}</button></div>
    <div class="toolbar-right"><label class="sort"><span>정렬</span><select v-model="travel.sortBy" @change="travel.visibleCount=18"><option value="rating">별점순</option><option value="reviews">리뷰 많은순</option><option value="name">이름순</option></select></label><label class="search"><span>⌕</span><input v-model="travel.searchQuery" type="search" placeholder="여행지, 지역을 검색해 보세요" /></label></div>
  </div>
  <p v-if="travel.loading" class="state">여행 정보를 불러오고 있어요…</p><p v-else-if="travel.error" class="state error">{{ travel.error }}</p>
  <div v-else-if="travel.visiblePlaces.length" class="place-grid"><TravelPlaceCard v-for="place in travel.visiblePlaces" :key="place.content_id" :place="place" :rating="travel.statsByPlace[place.content_id]?.average || place.average_rating" :review-count="travel.statsByPlace[place.content_id]?.count || place.review_count" :selected="selected?.content_id===place.content_id && reviewOpen" @select="openReviews(place.content_id)" /></div>
  <div v-else class="empty-search"><b>검색 결과가 없어요.</b><p>다른 여행지 이름이나 지역으로 검색해 보세요.</p><button @click="travel.searchQuery=''">검색어 지우기</button></div>
  <button v-if="travel.visibleCount < travel.filteredPlaces.length" class="more" @click="travel.visibleCount += 18">더 많은 여행지 보기 <span>({{ travel.filteredPlaces.length - travel.visibleCount }})</span></button>

  <Teleport to="body"><div v-if="reviewOpen && selected" class="review-overlay" @click.self="closeReviews"><section class="review-modal" role="dialog" aria-modal="true" :aria-label="`${selected.title} 리뷰`"><button class="modal-close" aria-label="닫기" @click="closeReviews">×</button><header><span>{{ selected.content_type_name }}</span><h2>{{ selected.title }}</h2><p>{{ selected.address || [selected.address1, selected.address2].filter(Boolean).join(' ') }}</p><p v-if="travel.detailLoading" class="detail-state">상세 정보를 불러오는 중…</p><p v-else-if="travel.detailError" class="detail-state error">{{ travel.detailError }}</p><p v-else-if="selected.telephone" class="detail-state">{{ selected.telephone }}</p></header><div class="review-content"><ReviewList :reviews="travel.currentReviews" :liked-review-ids="travel.likedReviewIds" @delete-review="deleteReview" @update-review="updateReview" @toggle-like="travel.toggleReviewLike" /><ReviewForm :place="selected" @submit-review="travel.submitReview" /></div></section></div></Teleport>
  <button v-if="!plannerOpen" class="planner-fab" @click="plannerOpen=true"><span>✦</span><b>AI 여행 플래너</b></button>
  <aside v-else class="floating-planner"><header><div><span>✦ AI TRAVEL PLANNER</span><h2>여행을 함께 계획해요</h2></div><button aria-label="AI 플래너 접기" @click="plannerOpen=false">×</button></header><ChatbotPanel :messages="chat.messages" :loading="chat.loading" :error="chat.error" @ask="ask" @clear="chat.clearMessages" /></aside>
  <AttributionFooter />
</template>

<style scoped>
.hero{min-height:430px;border-radius:28px;background:#e9f3ec;display:grid;grid-template-columns:1.1fr .9fr;align-items:center;padding:55px 7%;overflow:hidden}.eyebrow,.section-head span,.planner>div>span{font-size:.72rem;letter-spacing:.2em;font-weight:800;color:#27825d}.hero h1{margin:12px 0;font-family:Georgia,'Noto Serif KR',serif;font-size:clamp(2.7rem,5vw,4.8rem);line-height:1.07;letter-spacing:-.06em}.hero h1 em{color:#247152;font-style:normal}.hero-copy{color:#637169;line-height:1.8}.hero-button{display:inline-flex;gap:35px;margin-top:25px;background:#183f30;color:white;border-radius:99px;padding:14px 20px 14px 23px;font-weight:700}.hero-art{height:320px;position:relative;border-radius:50% 50% 12px 12px;background:#cbe3d2;overflow:hidden}.sun{position:absolute;width:90px;height:90px;border-radius:50%;background:#f7c86a;right:16%;top:13%}.hill{position:absolute;border-radius:50% 50% 0 0}.hill-one{background:#7eb994;width:95%;height:55%;bottom:0;left:-15%;transform:rotate(8deg)}.hill-two{background:#2a7959;width:80%;height:48%;right:-15%;bottom:-5%;transform:rotate(-9deg)}.pin{position:absolute;left:47%;top:46%;width:42px;height:52px;border-radius:50% 50% 50% 0;transform:rotate(-45deg);background:#fff;color:#e36f53;display:grid;place-items:center;font-size:1.4rem}.pin::first-letter{transform:rotate(45deg)}.hero-art p{position:absolute;right:8%;bottom:8%;color:white;font:700 2rem Georgia}.hero-art small{display:block;font:500 .75rem sans-serif}.section-head{display:flex;align-items:end;justify-content:space-between;margin:80px 0 25px}.section-head h2{font:700 2.1rem Georgia,'Noto Serif KR',serif;margin:6px 0 0}.section-head p{color:#77847d}.toolbar{display:flex;justify-content:space-between;gap:18px;margin-bottom:24px}.categories{display:flex;gap:7px;overflow:visible}.categories button{border:1px solid #dce5e0;background:white;border-radius:99px;padding:10px 15px;white-space:nowrap;color:#59675f;cursor:pointer}.categories button.active{background:#1e6548;color:white;border-color:#1e6548}.search{display:flex;align-items:center;min-width:275px;border-bottom:1px solid #9eaaa4}.search input{border:0;background:transparent;padding:10px;width:100%;outline:0}.place-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:22px}.state{text-align:center;padding:80px;color:#65736b}.error{color:#a23b2a}.more{display:block;margin:35px auto 75px;border:1px solid #bbc8c1;background:white;border-radius:99px;padding:13px 24px;cursor:pointer}.more span{color:#849087}.review-zone{display:grid;grid-template-columns:.8fr 1fr 1fr;gap:22px;padding:45px 0;border-top:1px solid #e0e7e3}.selected-place{padding:24px}.selected-place span{color:#25805b;font-weight:700}.selected-place h2{font:700 2rem Georgia;margin:8px 0 15px}.selected-place p{color:#6d7972;line-height:1.7}.planner{margin-top:45px;border-radius:28px;background:#193e31;color:white;padding:45px;display:grid;grid-template-columns:.8fr 1.2fr;gap:40px;align-items:center}.planner h2{font:700 2.2rem Georgia;margin:10px 0}.planner p{color:#c1d1c8;line-height:1.7}@media(max-width:900px){.hero{grid-template-columns:1fr}.hero-art{display:none}.place-grid{grid-template-columns:repeat(2,1fr)}.review-zone,.planner{grid-template-columns:1fr}.section-head{display:block}.toolbar{display:block}.search{margin-top:16px}.section-head p{margin-top:10px}}@media(max-width:560px){.hero{min-height:370px;padding:35px 24px}.place-grid{grid-template-columns:1fr}.planner{padding:28px}.review-zone{padding:25px 0}}
</style>
<style scoped>
.review-overlay,.review-modal,.floating-planner{overscroll-behavior:contain}.review-modal{scrollbar-gutter:stable}
</style>
<style scoped>
.modal-close{transition:background .18s,color .18s,transform .18s}.modal-close:hover{background:#d8e7df;color:#173e2f;transform:rotate(6deg)}.sort select:hover{border-color:#aac5b6;background:#f7faf8}.categories button {
  position: relative;
  z-index: 0;
  transition: background .18s, color .18s, border-color .18s, transform .18s, box-shadow .18s;
}.categories button:hover {
  border-color: #9dbdac;
  color: #1f684b;
  transform: translateY(-1px);
  box-shadow: 0 6px 15px rgba(0, 0, 0, 0.09);
  z-index: 1;
}.categories button.active:hover{color:#fff}.more{font-weight:700}
</style>
<style scoped>
.toolbar-right{display:flex;align-items:center;gap:18px}.sort{display:flex;align-items:center;gap:7px;white-space:nowrap;color:#718078;font-size:.78rem}.sort select{border:1px solid #dce5e0;border-radius:99px;background:#fff;padding:9px 30px 9px 13px;color:#34473d;outline:none;cursor:pointer}.sort select:focus{border-color:#277756;box-shadow:0 0 0 3px rgba(39,119,86,.1)}
.review-overlay{position:fixed;inset:0;z-index:1000;display:grid;place-items:center;padding:24px;background:rgba(11,28,21,.62);backdrop-filter:blur(5px)}.review-modal{position:relative;width:min(920px,100%);max-height:min(820px,calc(100vh - 48px));overflow:auto;border-radius:26px;background:#f7faf8;padding:32px;box-shadow:0 30px 90px rgba(0,0,0,.3)}.modal-close{position:absolute;right:20px;top:18px;width:38px;height:38px;border:0;border-radius:50%;background:#e5ede8;color:#345144;font-size:1.6rem;cursor:pointer}.review-modal>header{padding:4px 48px 23px 4px}.review-modal>header span{color:#27805c;font-size:.76rem;font-weight:800}.review-modal>header h2{margin:6px 0 9px;font:700 2rem Georgia,'Noto Serif KR',serif}.review-modal>header p{margin:0;color:#718078}.review-content{display:grid;grid-template-columns:1.1fr .9fr;gap:18px;align-items:start}.floating-planner{position:fixed;z-index:800;right:24px;top:92px;width:min(390px,calc(100vw - 32px));border:1px solid #dbe7e0;border-radius:22px;background:#f8fbf9;padding:16px;box-shadow:0 18px 55px rgba(20,56,39,.22)}.floating-planner>header{display:flex;justify-content:space-between;gap:12px;padding:3px 4px 13px}.floating-planner>header span{color:#27805c;font-size:.65rem;letter-spacing:.12em;font-weight:800}.floating-planner>header h2{margin:4px 0 0;font-size:1.1rem}.floating-planner>header button{width:32px;height:32px;border:0;border-radius:50%;background:#e3ece7;font-size:1.25rem;cursor:pointer}.planner-fab{position:fixed;z-index:800;right:24px;bottom:24px;display:flex;align-items:center;gap:9px;border:0;border-radius:99px;background:#174c38;color:#fff;padding:13px 18px;box-shadow:0 12px 35px rgba(18,65,46,.3);cursor:pointer}.planner-fab span{color:#f2c967}@media(max-width:720px){.review-overlay{align-items:end;padding:0}.review-modal{width:100%;max-height:90vh;border-radius:24px 24px 0 0;padding:24px 16px 18px}.review-modal>header h2{font-size:1.65rem}.review-content{grid-template-columns:1fr}.floating-planner{right:12px;left:12px;top:auto;bottom:12px;width:auto;max-height:78vh;overflow:auto}.planner-fab{right:14px;bottom:14px}.review-content :deep(.review-list-card){order:0}.review-content :deep(.review-form-card){order:1}}
@media(max-width:900px){.toolbar-right{margin-top:14px;justify-content:space-between}.toolbar-right .search{margin-top:0;flex:1}}@media(max-width:560px){.toolbar-right{display:grid;grid-template-columns:auto 1fr;gap:10px}.sort>span{display:none}.sort select{max-width:124px}.toolbar-right .search{min-width:0}}
</style>
<style scoped>
.empty-search{text-align:center;padding:65px 20px;border-radius:20px;background:#f1f5f2;color:#65746c}.empty-search b{font-size:1.15rem;color:#263b31}.empty-search p{margin:8px}.empty-search button{border:0;border-bottom:1px solid;background:transparent;color:#277756;cursor:pointer}.more{transition:background .2s,color .2s}.more:hover{background:#1e6548;color:#fff;border-color:#1e6548}@media(max-width:560px){.hero{min-height:350px;padding:32px 23px;border-radius:20px}.hero h1{font-size:2.55rem}.hero-copy br{display:none}.hero-button{margin-top:18px}.section-head{margin-top:55px}.section-head h2{font-size:1.85rem}.section-head p{font-size:.84rem}.place-grid{gap:12px}.categories{margin-right:-12px}.planner{padding:28px 20px;overflow:hidden}.planner h2{font-size:1.85rem;letter-spacing:-.04em}}
</style>
