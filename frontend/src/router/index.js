import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import Campaigns from '../views/Campaigns.vue'
import Monitoring from '../views/Monitoring.vue'
import MonitoringDashboard from '../views/MonitoringDashboard.vue'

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
  },
  {
    path: '/monitoring',
    name: 'MonitoringDashboard',
    component: MonitoringDashboard
  },
  {
    path: '/monitoring/:id',
    name: 'Monitoring',
    component: Monitoring
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router

