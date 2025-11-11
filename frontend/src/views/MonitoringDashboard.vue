<template>
  <div class="min-h-screen bg-gray-50 py-8">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <!-- Header -->
      <div class="mb-8">
        <h1 class="text-3xl font-bold text-gray-900">Global Monitoring Dashboard</h1>
        <p class="text-gray-600 mt-2">Overview of all campaign generation tasks</p>
      </div>

      <!-- Loading State -->
      <div v-if="loading" class="flex justify-center items-center py-12">
        <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600"></div>
      </div>

      <!-- Error State -->
      <div v-else-if="error" class="bg-red-50 border border-red-200 rounded-lg p-6">
        <p class="text-red-800">{{ error }}</p>
      </div>

      <!-- Content -->
      <div v-else>
        <!-- Global Stats -->
        <div class="grid grid-cols-1 md:grid-cols-5 gap-4 mb-8">
          <div class="bg-white rounded-lg shadow-sm p-6">
            <div class="flex items-center justify-between">
              <div>
                <p class="text-sm text-gray-600">Total Campaigns</p>
                <p class="text-2xl font-bold text-gray-900">{{ campaigns.length }}</p>
              </div>
              <div class="text-3xl">🎯</div>
            </div>
          </div>

          <div class="bg-white rounded-lg shadow-sm p-6">
            <div class="flex items-center justify-between">
              <div>
                <p class="text-sm text-gray-600">Total Tasks</p>
                <p class="text-2xl font-bold text-gray-900">{{ globalStats.totalTasks }}</p>
              </div>
              <div class="text-3xl">📋</div>
            </div>
          </div>

          <div class="bg-white rounded-lg shadow-sm p-6">
            <div class="flex items-center justify-between">
              <div>
                <p class="text-sm text-gray-600">Completed</p>
                <p class="text-2xl font-bold text-green-600">{{ globalStats.completed }}</p>
              </div>
              <div class="text-3xl">✅</div>
            </div>
          </div>

          <div class="bg-white rounded-lg shadow-sm p-6">
            <div class="flex items-center justify-between">
              <div>
                <p class="text-sm text-gray-600">Processing</p>
                <p class="text-2xl font-bold text-blue-600">{{ globalStats.processing }}</p>
              </div>
              <div class="text-3xl">⏳</div>
            </div>
          </div>

          <div class="bg-white rounded-lg shadow-sm p-6">
            <div class="flex items-center justify-between">
              <div>
                <p class="text-sm text-gray-600">Failed</p>
                <p class="text-2xl font-bold text-red-600">{{ globalStats.failed }}</p>
              </div>
              <div class="text-3xl">❌</div>
            </div>
          </div>
        </div>

        <!-- Performance Overview -->
        <div v-if="globalStats.avgDuration > 0" class="bg-white rounded-lg shadow-sm p-6 mb-8">
          <h3 class="text-lg font-semibold mb-4">⚡ Global Performance</h3>
          <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
            <div>
              <p class="text-sm text-gray-600">Average Task Duration</p>
              <p class="text-xl font-bold text-gray-900">{{ globalStats.avgDuration.toFixed(2) }}s</p>
            </div>
            <div>
              <p class="text-sm text-gray-600">Success Rate</p>
              <p class="text-xl font-bold text-green-600">{{ globalStats.successRate.toFixed(1) }}%</p>
            </div>
            <div>
              <p class="text-sm text-gray-600">Fastest Task</p>
              <p class="text-xl font-bold text-green-600">{{ globalStats.minDuration.toFixed(2) }}s</p>
            </div>
            <div>
              <p class="text-sm text-gray-600">Slowest Task</p>
              <p class="text-xl font-bold text-orange-600">{{ globalStats.maxDuration.toFixed(2) }}s</p>
            </div>
          </div>
        </div>

        <!-- Campaigns List -->
        <div class="space-y-6">
          <div v-if="campaigns.length === 0" class="bg-white rounded-lg shadow-sm p-12 text-center">
            <p class="text-gray-500">No campaigns found</p>
            <router-link to="/" class="text-indigo-600 hover:text-indigo-800 mt-2 inline-block">
              Create your first campaign
            </router-link>
          </div>

          <div 
            v-for="campaign in campaigns" 
            :key="campaign.id"
            class="bg-white rounded-lg shadow-sm overflow-hidden"
          >
            <!-- Campaign Header -->
            <div class="bg-gradient-to-r from-indigo-500 to-purple-600 px-6 py-4 flex items-center justify-between">
              <div>
                <h3 class="text-lg font-semibold text-white">{{ campaign.campaign_name }}</h3>
                <p class="text-indigo-100 text-sm">Job ID: {{ campaign.id.slice(0, 8) }}...</p>
              </div>
              <div class="flex items-center gap-4">
                <span 
                  class="px-3 py-1 rounded-full text-sm font-medium"
                  :class="getStatusBadgeClass(campaign.status)"
                >
                  {{ getStatusIcon(campaign.status) }} {{ campaign.status }}
                </span>
                <router-link
                  :to="`/monitoring/${campaign.id}`"
                  class="px-4 py-2 bg-white text-indigo-600 rounded-lg hover:bg-indigo-50 transition-colors text-sm font-medium"
                >
                  View Details →
                </router-link>
              </div>
            </div>

            <!-- Campaign Stats -->
            <div class="p-6">
              <div class="grid grid-cols-2 md:grid-cols-6 gap-4 mb-4">
                <div>
                  <p class="text-xs text-gray-600">Products</p>
                  <p class="text-lg font-semibold">{{ campaign.products_count }}</p>
                </div>
                <div>
                  <p class="text-xs text-gray-600">Markets</p>
                  <p class="text-lg font-semibold">{{ campaign.markets_count }}</p>
                </div>
                <div>
                  <p class="text-xs text-gray-600">Total Tasks</p>
                  <p class="text-lg font-semibold">{{ campaign.stats.total }}</p>
                </div>
                <div>
                  <p class="text-xs text-gray-600">Completed</p>
                  <p class="text-lg font-semibold text-green-600">{{ campaign.stats.completed }}</p>
                </div>
                <div>
                  <p class="text-xs text-gray-600">Processing</p>
                  <p class="text-lg font-semibold text-blue-600">{{ campaign.stats.processing }}</p>
                </div>
                <div>
                  <p class="text-xs text-gray-600">Failed</p>
                  <p class="text-lg font-semibold text-red-600">{{ campaign.stats.failed }}</p>
                </div>
              </div>

              <!-- Progress Bar -->
              <div class="mb-4">
                <div class="flex items-center justify-between text-sm mb-1">
                  <span class="text-gray-600">Progress</span>
                  <span class="font-semibold">{{ campaign.progress }}%</span>
                </div>
                <div class="w-full bg-gray-200 rounded-full h-2.5">
                  <div 
                    class="h-2.5 rounded-full transition-all duration-300"
                    :class="campaign.status === 'completed' ? 'bg-green-500' : campaign.status === 'failed' ? 'bg-red-500' : 'bg-blue-500'"
                    :style="{ width: campaign.progress + '%' }"
                  ></div>
                </div>
              </div>

              <!-- Performance Metrics -->
              <div v-if="campaign.stats.avgDuration > 0" class="grid grid-cols-3 gap-4 pt-4 border-t">
                <div>
                  <p class="text-xs text-gray-600">Avg Duration</p>
                  <p class="text-sm font-semibold">{{ campaign.stats.avgDuration.toFixed(2) }}s</p>
                </div>
                <div>
                  <p class="text-xs text-gray-600">Success Rate</p>
                  <p class="text-sm font-semibold text-green-600">{{ campaign.stats.successRate.toFixed(1) }}%</p>
                </div>
                <div>
                  <p class="text-xs text-gray-600">Created</p>
                  <p class="text-sm">{{ formatDate(campaign.created_at) }}</p>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Auto-refresh indicator -->
        <div v-if="hasProcessing" class="mt-6 text-center">
          <p class="text-sm text-gray-600">
            🔄 Auto-refreshing every 3 seconds...
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'

const campaigns = ref([])
const loading = ref(true)
const error = ref(null)
let refreshInterval = null

// Fetch all campaigns with their subtasks
const fetchData = async () => {
  try {
    // Fetch campaigns list
    const campaignsResponse = await fetch('http://localhost:8000/api/campaigns')
    if (!campaignsResponse.ok) throw new Error('Failed to fetch campaigns')
    const campaignsData = await campaignsResponse.json()

    // Fetch subtasks for each campaign
    const campaignsWithStats = await Promise.all(
      campaignsData.map(async (campaign) => {
        try {
          const subtasksResponse = await fetch(`http://localhost:8000/api/campaign/${campaign.id}/subtasks`)
          const subtasksData = await subtasksResponse.json()
          
          // Calculate stats
          const stats = calculateStats(subtasksData.subtasks || {})
          
          return {
            ...campaign,
            stats
          }
        } catch (err) {
          console.error(`Error fetching subtasks for ${campaign.id}:`, err)
          return {
            ...campaign,
            stats: { total: 0, completed: 0, processing: 0, failed: 0, avgDuration: 0, successRate: 0 }
          }
        }
      })
    )

    campaigns.value = campaignsWithStats
    loading.value = false
  } catch (err) {
    error.value = err.message
    loading.value = false
  }
}

// Calculate stats from subtasks
const calculateStats = (subtasksByProduct) => {
  let total = 0
  let completed = 0
  let processing = 0
  let failed = 0
  let durations = []

  Object.values(subtasksByProduct).forEach(productTasks => {
    productTasks.forEach(task => {
      total++
      if (task.status === 'completed') {
        completed++
        if (task.duration_seconds) {
          durations.push(task.duration_seconds)
        }
      } else if (task.status === 'processing') {
        processing++
      } else if (task.status === 'failed') {
        failed++
      }
    })
  })

  const avgDuration = durations.length > 0 
    ? durations.reduce((a, b) => a + b, 0) / durations.length 
    : 0
  
  const successRate = total > 0 ? (completed / total * 100) : 0

  return {
    total,
    completed,
    processing,
    failed,
    avgDuration,
    successRate,
    durations  // Return all durations for global stats
  }
}

// Global stats across all campaigns
const globalStats = computed(() => {
  let totalTasks = 0
  let completed = 0
  let processing = 0
  let failed = 0
  let allDurations = []

  campaigns.value.forEach(campaign => {
    totalTasks += campaign.stats.total
    completed += campaign.stats.completed
    processing += campaign.stats.processing
    failed += campaign.stats.failed
    
    // Collect all individual durations from this campaign's stats
    if (campaign.stats.durations && campaign.stats.durations.length > 0) {
      allDurations.push(...campaign.stats.durations)
    }
  })

  const avgDuration = allDurations.length > 0
    ? allDurations.reduce((a, b) => a + b, 0) / allDurations.length
    : 0

  const minDuration = allDurations.length > 0 ? Math.min(...allDurations) : 0
  const maxDuration = allDurations.length > 0 ? Math.max(...allDurations) : 0
  const successRate = totalTasks > 0 ? (completed / totalTasks * 100) : 0

  return {
    totalTasks,
    completed,
    processing,
    failed,
    avgDuration,
    minDuration,
    maxDuration,
    successRate
  }
})

// Check if any campaign is processing
const hasProcessing = computed(() => {
  return campaigns.value.some(c => c.status === 'processing')
})

// Helper functions
const getStatusIcon = (status) => {
  const icons = {
    pending: '⏸️',
    processing: '⏳',
    completed: '✅',
    failed: '❌'
  }
  return icons[status] || '❓'
}

const getStatusBadgeClass = (status) => {
  const classes = {
    pending: 'bg-gray-100 text-gray-800',
    processing: 'bg-blue-100 text-blue-800',
    completed: 'bg-green-100 text-green-800',
    failed: 'bg-red-100 text-red-800'
  }
  return classes[status] || 'bg-gray-100 text-gray-800'
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleString('en-US', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// Lifecycle
onMounted(async () => {
  await fetchData()
  
  // Auto-refresh if any campaign is processing
  refreshInterval = setInterval(async () => {
    if (hasProcessing.value) {
      await fetchData()
    }
  }, 3000)
})

onUnmounted(() => {
  if (refreshInterval) {
    clearInterval(refreshInterval)
  }
})
</script>

