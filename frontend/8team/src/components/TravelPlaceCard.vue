<script setup>
import { computed, ref, watch } from 'vue'
const props = defineProps({ place: Object, selected: Boolean, rating: { type: Number, default: 0 }, reviewCount: { type: Number, default: 0 } })
defineEmits(['select'])
const failed = ref(false)
const imageUrl = computed(() => (props.place.thumbnail_url || props.place.image_url)?.replace('http://', 'https://'))
watch(imageUrl, () => { failed.value = false })
const showImage = computed(() => imageUrl.value && !failed.value)
const location = computed(() => (props.place.address || '').replace('전남광주통합특별시 ', '').split(' ').slice(0, 2).join(' ') || '광주·전라')
</script>
<template>
  <article class="place-card" :class="{ selected }" tabindex="0" @click="$emit('select')" @keyup.enter="$emit('select')">
    <div class="place-image">
      <img v-if="showImage" :src="imageUrl" :alt="place.title" @error="failed = true" />
      <div v-else class="fallback" aria-hidden="true"><span class="fallback-mark">L</span><span>LOCAL DISCOVERY</span></div>
      <span class="category-badge">{{ place.content_type_name }}</span><span v-if="selected" class="selected-badge">선택됨</span>
    </div>
    <div class="place-info"><p class="location">{{ location }}</p><h3>{{ place.title }}</h3><div class="review-summary"><span class="rating-star">★</span><b>{{ reviewCount ? rating.toFixed(1) : '0.0' }}</b><span>리뷰 {{ reviewCount }}개</span></div><p class="address">{{ place.address || '주소 정보가 없습니다.' }}</p><div class="card-foot"><span>리뷰 보기</span><span>→</span></div></div>
  </article>
</template>
<style scoped>
.review-summary{display:flex;align-items:center;gap:5px;margin-top:7px;font-size:.78rem}.review-summary .rating-star{color:#f2b84b;font-size:1rem}.review-summary b{color:#39483f}.review-summary span:last-child{color:#87938c}
.place-card{border:1px solid #e0e8e3;border-radius:18px;background:#fff;overflow:hidden;cursor:pointer;transition:transform .25s,box-shadow .25s,border-color .25s;outline:none}.place-card:hover,.place-card:focus-visible{transform:translateY(-5px);box-shadow:0 18px 45px rgba(34,70,53,.13);border-color:#a7c8b6}.place-card.selected{border-color:#287b5a;box-shadow:0 0 0 2px rgba(40,123,90,.1)}.place-image{height:190px;position:relative;overflow:hidden;background:#dcebe1}.place-image img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .45s}.place-card:hover img{transform:scale(1.04)}.fallback{height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:9px;background:radial-gradient(circle at 75% 20%,#f4cc78 0 12%,transparent 12.5%),linear-gradient(155deg,#e9f1e9 0 50%,#b9d4bf 50% 72%,#629a78 72%);color:rgba(19,69,49,.65);font:700 .65rem Georgia;letter-spacing:.18em}.fallback-mark{display:grid;place-items:center;width:42px;height:42px;border-radius:14px;background:#fff;color:#267453;font:700 1.35rem sans-serif;box-shadow:0 8px 20px rgba(30,85,60,.14)}.category-badge,.selected-badge{position:absolute;top:12px;padding:6px 10px;border-radius:99px;font-size:.72rem;font-weight:750;backdrop-filter:blur(8px)}.category-badge{left:12px;background:rgba(255,255,255,.9);color:#285b45}.selected-badge{right:12px;background:#1e6749;color:#fff}.place-info{padding:17px 18px 15px}.location{margin:0 0 6px;color:#27805c;font-size:.72rem;font-weight:750}.place-info h3{margin:0;color:#17241e;font-size:1.08rem;font-weight:750;letter-spacing:-.025em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.address{height:40px;margin:8px 0 13px;color:#718078;font-size:.82rem;line-height:1.55;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}.card-foot{display:flex;justify-content:space-between;border-top:1px solid #edf1ee;padding-top:12px;color:#8a9790;font-size:.76rem;font-weight:650}.place-card:hover .card-foot{color:#267354}@media(max-width:560px){.place-card{display:grid;grid-template-columns:118px 1fr;min-height:150px}.place-image{height:100%;min-height:150px}.category-badge{top:8px;left:8px;padding:5px 8px}.selected-badge{display:none}.place-info{padding:15px}.address{margin-bottom:9px}.fallback span:last-child{display:none}.fallback-mark{width:34px;height:34px}}
</style>
