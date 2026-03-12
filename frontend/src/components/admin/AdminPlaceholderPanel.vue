<template>
  <section class="bg-white rounded-2xl border border-gray-200">
    <div class="px-5 py-4 border-b border-gray-200">
      <h2 class="text-base font-semibold text-gray-900">{{ title }}</h2>
      <p v-if="description" class="mt-1 text-sm text-gray-500">{{ description }}</p>
    </div>
    <div class="p-5 text-sm text-gray-600">
      <p>UI placeholder only. No backend/API logic implemented.</p>
    </div>
  </section>
</template>

<script setup lang="ts">
defineProps<{
  title: string
  description?: string
}>()
</script>
