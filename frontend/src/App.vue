<script setup>
import { ref } from 'vue'
import CampaignForm from './components/CampaignForm.vue'
import { Sparkles } from 'lucide-vue-next'

const showJsonOutput = ref(false)
const generatedJson = ref(null)

const handleJsonGenerated = (data) => {
  generatedJson.value = data
  showJsonOutput.value = true
}

const downloadJson = () => {
  const dataStr = JSON.stringify(generatedJson.value, null, 2)
  const dataBlob = new Blob([dataStr], { type: 'application/json' })
  const url = URL.createObjectURL(dataBlob)
  const link = document.createElement('a')
  link.href = url
  link.download = `${generatedJson.value.campaign_name.toLowerCase().replace(/ /g, '_')}_campaign.json`
  link.click()
  URL.revokeObjectURL(url)
}

const copyToClipboard = () => {
  navigator.clipboard.writeText(JSON.stringify(generatedJson.value, null, 2))
}
</script>

<template>
  <div class="min-h-screen bg-gradient-to-br from-red-50 via-white to-gray-50">
    <!-- Header -->
    <header class="border-b bg-white/80 backdrop-blur-sm sticky top-0 z-50">
      <div class="container mx-auto px-4 py-4 flex items-center justify-between">
        <div class="flex items-center gap-3">
          <div class="w-10 h-10 bg-primary rounded-lg flex items-center justify-center">
            <Sparkles class="w-6 h-6 text-white" />
          </div>
          <div>
            <h1 class="text-2xl font-bold text-gray-900">Genga Studio</h1>
            <p class="text-sm text-muted-foreground">Campaign Builder</p>
          </div>
        </div>
        <div class="text-sm text-muted-foreground">
          Create beautiful marketing campaigns
        </div>
      </div>
    </header>

    <!-- Main Content -->
    <main class="container mx-auto px-4 py-8">
      <div class="max-w-5xl mx-auto">
        <div class="mb-8 text-center">
          <h2 class="text-3xl font-bold text-gray-900 mb-2">
            Build Your Campaign
          </h2>
          <p class="text-muted-foreground">
            Fill in the details below to create your campaign configuration
          </p>
        </div>

        <CampaignForm @json-generated="handleJsonGenerated" />

        <!-- JSON Output Section -->
        <div v-if="showJsonOutput" class="mt-8">
          <div class="bg-white rounded-lg border shadow-sm p-6">
            <div class="flex items-center justify-between mb-4">
              <h3 class="text-lg font-semibold">Generated Configuration</h3>
              <div class="flex gap-2">
                <button
                  @click="copyToClipboard"
                  class="inline-flex items-center gap-2 px-3 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50"
                >
                  Copy
                </button>
                <button
                  @click="downloadJson"
                  class="inline-flex items-center gap-2 px-3 py-2 text-sm font-medium text-white bg-primary rounded-md hover:bg-primary/90"
                >
                  Download JSON
                </button>
              </div>
            </div>
            <pre class="bg-slate-950 text-slate-50 p-4 rounded-md overflow-x-auto text-sm">{{ JSON.stringify(generatedJson, null, 2) }}</pre>
          </div>
        </div>
      </div>
    </main>

    <!-- Footer -->
    <footer class="border-t mt-16 py-8">
      <div class="container mx-auto px-4 text-center text-sm text-muted-foreground">
        <p>&copy; 2025 Genga Studio. All rights reserved.</p>
      </div>
    </footer>
  </div>
</template>

