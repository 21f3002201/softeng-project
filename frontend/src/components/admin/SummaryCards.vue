<template>
  <section class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
    <div
      v-for="card in cards"
      :key="card.label"
      class="bg-white rounded-2xl border border-gray-200 p-5"
    >
      <div class="text-sm text-gray-500">{{ card.label }}</div>
      <div class="mt-2 text-2xl font-semibold text-gray-900">{{ card.value }}</div>
      <div v-if="card.helper" class="mt-2 text-xs text-gray-500">{{ card.helper }}</div>
    </div>
  </section>
</template>

<script setup lang="ts">
type SummaryCard = {
  label: string
  value: string
  helper?: string
}

defineProps<{
  cards: SummaryCard[]
}>()
</script>
