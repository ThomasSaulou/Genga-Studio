import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import Campaigns from '../views/Campaigns.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home
  },
  {
    path: '/campaigns',
    name: 'Campaigns',
    component: Campaigns
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router

