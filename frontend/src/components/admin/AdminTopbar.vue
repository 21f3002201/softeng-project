<template>
  <header class="sticky top-0 z-10 bg-white/70 backdrop-blur border-b border-gray-200">
    <div class="flex items-center justify-between px-6 py-4">
      <div>
        <h1 class="text-lg md:text-xl font-semibold text-gray-900">{{ title }}</h1>
        <p v-if="subtitle" class="text-sm text-gray-500">{{ subtitle }}</p>
      </div>
      <div class="text-sm text-gray-600">
        <span class="hidden sm:inline">{{ todayLabel }}</span>
      </div>
    </div>
  </header>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  title: string
  subtitle?: string
}>()

const todayLabel = computed(() => {
  const formatter = new Intl.DateTimeFormat(undefined, {
    weekday: 'short',
    year: 'numeric',
    month: 'short',
    day: '2-digit'
  })
  return formatter.format(new Date())
})
</script>
