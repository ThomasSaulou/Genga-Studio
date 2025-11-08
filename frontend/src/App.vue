<script setup>
import CampaignForm from './components/CampaignForm.vue'
import { Sparkles } from 'lucide-vue-next'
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

        <CampaignForm />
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

