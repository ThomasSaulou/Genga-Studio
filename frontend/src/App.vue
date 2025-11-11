<script setup>
import { Sparkles } from 'lucide-vue-next'
</script>

<template>
  <div class="min-h-screen bg-gradient-to-br from-red-50 via-white to-gray-50">
    <!-- Header -->
    <header class="border-b bg-white/80 backdrop-blur-sm sticky top-0 z-50">
      <div class="container mx-auto px-4 py-4 flex items-center justify-between">
        <router-link to="/" class="flex items-center gap-3">
          <div class="w-10 h-10 bg-primary rounded-lg flex items-center justify-center">
            <Sparkles class="w-6 h-6 text-white" />
          </div>
          <div>
            <h1 class="text-2xl font-bold text-gray-900">Genga Studio</h1>
            <p class="text-sm text-muted-foreground">Campaign Builder</p>
          </div>
        </router-link>
        <nav class="flex gap-4">
          <router-link 
            to="/" 
            class="px-4 py-2 rounded-md hover:bg-gray-100 transition-colors"
            :class="{ 'bg-gray-100 font-medium': $route.path === '/' }"
          >
            Create Campaign
          </router-link>
          <router-link 
            to="/campaigns" 
            class="px-4 py-2 rounded-md hover:bg-gray-100 transition-colors"
            :class="{ 'bg-gray-100 font-medium': $route.path === '/campaigns' }"
          >
            View Campaigns
          </router-link>
          <router-link 
            to="/monitoring" 
            class="px-4 py-2 rounded-md hover:bg-gray-100 transition-colors flex items-center gap-2"
            :class="{ 'bg-gray-100 font-medium': $route.path.startsWith('/monitoring') }"
          >
            📊 Monitoring
          </router-link>
        </nav>
      </div>
    </header>

    <!-- Main Content -->
    <main>
      <router-view />
    </main>

    <!-- Footer -->
    <footer class="border-t mt-16 py-8">
      <div class="container mx-auto px-4 text-center text-sm text-muted-foreground">
        <p>&copy; 2025 Genga Studio. All rights reserved.</p>
      </div>
    </footer>
  </div>
</template>
