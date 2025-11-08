<template>
  <div class="container mx-auto px-4 py-8">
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
  </div>
</template>

<script setup>
import CampaignForm from '../components/CampaignForm.vue'
</script>

