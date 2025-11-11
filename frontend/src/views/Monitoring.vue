<template>
  <div class="min-h-screen bg-gray-50 py-8">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <!-- Header -->
      <div class="mb-8">
        <router-link 
          to="/campaigns" 
          class="text-indigo-600 hover:text-indigo-800 flex items-center gap-2 mb-4"
        >
          ← Back to Campaigns
        </router-link>
        <h1 class="text-3xl font-bold text-gray-900">Campaign Monitoring</h1>
        <p class="text-gray-600 mt-2">Task execution details and timing</p>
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
      <div v-else-if="campaign">
        <!-- Campaign Info Card -->
        <div class="bg-white rounded-lg shadow-sm p-6 mb-6">
          <h2 class="text-xl font-semibold mb-4">{{ campaign.campaign_name }}</h2>
          <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <p class="text-sm text-gray-600">Job ID</p>
              <p class="font-mono text-sm">{{ jobId.slice(0, 8) }}...</p>
            </div>
            <div>
              <p class="text-sm text-gray-600">Status</p>
              <span 
                class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium"
                :class="statusClass"
              >
                {{ campaign.status }}
              </span>
            </div>
            <div>
              <p class="text-sm text-gray-600">Progress</p>
              <p class="font-semibold">{{ campaign.progress }}%</p>
            </div>
            <div>
              <p class="text-sm text-gray-600">Creatives</p>
              <p class="font-semibold">{{ campaign.completed_creatives }} / {{ campaign.total_creatives }}</p>
            </div>
          </div>
        </div>

        <!-- Summary Stats -->
        <div class="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
          <div class="bg-white rounded-lg shadow-sm p-6">
            <div class="flex items-center justify-between">
              <div>
                <p class="text-sm text-gray-600">Total Tasks</p>
                <p class="text-2xl font-bold text-gray-900">{{ stats.total }}</p>
              </div>
              <div class="text-3xl">📋</div>
            </div>
          </div>

          <div class="bg-white rounded-lg shadow-sm p-6">
            <div class="flex items-center justify-between">
              <div>
                <p class="text-sm text-gray-600">Completed</p>
                <p class="text-2xl font-bold text-green-600">{{ stats.completed }}</p>
              </div>
              <div class="text-3xl">✅</div>
            </div>
          </div>

          <div class="bg-white rounded-lg shadow-sm p-6">
            <div class="flex items-center justify-between">
              <div>
                <p class="text-sm text-gray-600">Processing</p>
                <p class="text-2xl font-bold text-blue-600">{{ stats.processing }}</p>
              </div>
              <div class="text-3xl">⏳</div>
            </div>
          </div>

          <div class="bg-white rounded-lg shadow-sm p-6">
            <div class="flex items-center justify-between">
              <div>
                <p class="text-sm text-gray-600">Failed</p>
                <p class="text-2xl font-bold text-red-600">{{ stats.failed }}</p>
              </div>
              <div class="text-3xl">❌</div>
            </div>
          </div>
        </div>

        <!-- Timing Stats -->
        <div v-if="stats.avgDuration > 0" class="bg-white rounded-lg shadow-sm p-6 mb-6">
          <h3 class="text-lg font-semibold mb-4">⚡ Performance Metrics</h3>
          <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div>
              <p class="text-sm text-gray-600">Average Duration</p>
              <p class="text-xl font-bold text-gray-900">{{ stats.avgDuration.toFixed(2) }}s</p>
            </div>
            <div>
              <p class="text-sm text-gray-600">Fastest Task</p>
              <p class="text-xl font-bold text-green-600">{{ stats.minDuration.toFixed(2) }}s</p>
            </div>
            <div>
              <p class="text-sm text-gray-600">Slowest Task</p>
              <p class="text-xl font-bold text-orange-600">{{ stats.maxDuration.toFixed(2) }}s</p>
            </div>
          </div>
        </div>

        <!-- Tasks by Product -->
        <div class="space-y-6">
          <div 
            v-for="(tasks, productName) in subtasksByProduct" 
            :key="productName"
            class="bg-white rounded-lg shadow-sm overflow-hidden"
          >
            <div class="bg-gradient-to-r from-indigo-500 to-purple-600 px-6 py-4">
              <h3 class="text-lg font-semibold text-white">📦 {{ productName }}</h3>
              <p class="text-indigo-100 text-sm">{{ tasks.length }} tasks</p>
            </div>

            <div class="overflow-x-auto">
              <table class="min-w-full divide-y divide-gray-200">
                <thead class="bg-gray-50">
                  <tr>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Task
                    </th>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Status
                    </th>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Started
                    </th>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Completed
                    </th>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Duration
                    </th>
                  </tr>
                </thead>
                <tbody class="bg-white divide-y divide-gray-200">
                  <tr 
                    v-for="task in tasks" 
                    :key="task.id"
                    :class="getRowClass(task.status)"
                  >
                    <td class="px-6 py-4 whitespace-nowrap">
                      <div class="text-sm font-medium text-gray-900">{{ task.task_name }}</div>
                      <div v-if="task.error" class="text-xs text-red-600 mt-1">{{ task.error }}</div>
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap">
                      <span 
                        class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium"
                        :class="getStatusBadgeClass(task.status)"
                      >
                        {{ getStatusIcon(task.status) }} {{ task.status }}
                      </span>
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {{ formatDateTime(task.started_at) }}
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {{ formatDateTime(task.completed_at) }}
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap">
                      <span 
                        v-if="task.duration_seconds"
                        class="text-sm font-semibold"
                        :class="getDurationClass(task.duration_seconds)"
                      >
                        {{ task.duration_seconds.toFixed(2) }}s
                      </span>
                      <span v-else class="text-sm text-gray-400">-</span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>

        <!-- Auto-refresh indicator -->
        <div v-if="campaign.status === 'processing'" class="mt-6 text-center">
          <p class="text-sm text-gray-600">
            🔄 Auto-refreshing every 2 seconds...
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const jobId = ref(route.params.id)

const campaign = ref(null)
const subtasks = ref([])
const loading = ref(true)
const error = ref(null)
let refreshInterval = null

// Fetch campaign data
const fetchCampaign = async () => {
  try {
    const response = await fetch(`http://localhost:8000/api/campaign/${jobId.value}`)
    if (!response.ok) throw new Error('Failed to fetch campaign')
    campaign.value = await response.json()
  } catch (err) {
    error.value = err.message
  }
}

// Fetch subtasks
const fetchSubtasks = async () => {
  try {
    const response = await fetch(`http://localhost:8000/api/campaign/${jobId.value}/subtasks`)
    if (!response.ok) throw new Error('Failed to fetch subtasks')
    const data = await response.json()
    subtasks.value = data.subtasks || {}
  } catch (err) {
    error.value = err.message
  }
}

// Load data
const loadData = async () => {
  loading.value = true
  error.value = null
  
  await Promise.all([
    fetchCampaign(),
    fetchSubtasks()
  ])
  
  loading.value = false
}

// Group subtasks by product
const subtasksByProduct = computed(() => {
  return subtasks.value
})

// Calculate stats
const stats = computed(() => {
  let total = 0
  let completed = 0
  let processing = 0
  let failed = 0
  let durations = []

  Object.values(subtasks.value).forEach(productTasks => {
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
  
  const minDuration = durations.length > 0 ? Math.min(...durations) : 0
  const maxDuration = durations.length > 0 ? Math.max(...durations) : 0

  return {
    total,
    completed,
    processing,
    failed,
    avgDuration,
    minDuration,
    maxDuration
  }
})

// Status badge class
const statusClass = computed(() => {
  if (!campaign.value) return ''
  
  const status = campaign.value.status
  return {
    'bg-yellow-100 text-yellow-800': status === 'pending',
    'bg-blue-100 text-blue-800': status === 'processing',
    'bg-green-100 text-green-800': status === 'completed',
    'bg-red-100 text-red-800': status === 'failed'
  }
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

const getRowClass = (status) => {
  if (status === 'failed') return 'bg-red-50'
  if (status === 'processing') return 'bg-blue-50'
  return ''
}

const getDurationClass = (duration) => {
  if (duration < 5) return 'text-green-600'
  if (duration < 15) return 'text-yellow-600'
  return 'text-orange-600'
}

const formatDateTime = (dateString) => {
  if (!dateString) return '-'
  const date = new Date(dateString)
  return date.toLocaleString('en-US', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

// Lifecycle
onMounted(async () => {
  await loadData()
  
  // Auto-refresh if processing
  if (campaign.value?.status === 'processing') {
    refreshInterval = setInterval(loadData, 2000)
  }
})

onUnmounted(() => {
  if (refreshInterval) {
    clearInterval(refreshInterval)
  }
})
</script>

