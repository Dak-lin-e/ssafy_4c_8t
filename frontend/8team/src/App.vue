<script setup>
import { RouterView } from 'vue-router'
</script>

<template>
  <header class="app-header">
    <div class="brand"><span class="brand-mark">^o^</span><span>광주, 전라 좋네!<small>광주·전라 여행의 시작</small></span></div>
  </header>
  <main><RouterView /></main>
</template>

<style scoped>
.app-header{height:76px;display:flex;align-items:center}.brand{display:flex;align-items:center;gap:10px;color:#12231b;font-size:1.2rem;font-weight:800}.brand-mark{display:grid;place-items:center;width:38px;height:38px;border-radius:12px;background:#1d6b4b;color:white}.brand small{display:block;color:#7c8b83;font-size:.68rem;font-weight:500}@media(max-width:650px){.app-header{height:62px}.brand{font-size:.9rem;gap:7px}.brand-mark{width:30px;height:30px;border-radius:9px}.brand small{display:none}}
</style>
