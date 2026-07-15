import { createRouter, createWebHistory } from 'vue-router'
import TravelView from '../views/TravelView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'travel', component: TravelView },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

export default router
