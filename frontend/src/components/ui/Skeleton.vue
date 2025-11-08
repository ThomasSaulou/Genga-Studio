<template>
  <div :class="cn('animate-pulse rounded-md bg-gray-200', $attrs.class)"></div>
</template>

<script setup>
import { cn } from '../../lib/utils'
</script>

<style scoped>
@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

.animate-pulse {
  animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}
</style>

