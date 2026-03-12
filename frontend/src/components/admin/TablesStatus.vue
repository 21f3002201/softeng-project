<template>
  <section class="bg-white rounded-2xl border border-gray-200">
    <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
      <h2 class="text-base font-semibold text-gray-900">Tables</h2>
      <div class="text-xs text-gray-500">Placeholder UI</div>
    </div>

    <div class="p-5">
      <div class="flex flex-wrap gap-2 mb-4">
        <span class="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium bg-green-50 text-green-700 border border-green-200">
          Available
        </span>
        <span class="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium bg-red-50 text-red-700 border border-red-200">
          Occupied
        </span>
        <span class="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium bg-yellow-50 text-yellow-700 border border-yellow-200">
          Reserved
        </span>
      </div>

      <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-3">
        <div
          v-for="table in tables"
          :key="table.number"
          class="rounded-xl border border-gray-200 p-4"
        >
          <div class="text-sm font-medium text-gray-900">Table {{ table.number }}</div>
          <div class="mt-2">
            <span
              class="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium"
              :class="tableStatusClass(table.status)"
            >
              {{ table.status }}
            </span>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
type TableStatus = 'Available' | 'Occupied' | 'Reserved'

type RestaurantTable = {
  number: number
  status: TableStatus
}

defineProps<{
  tables: RestaurantTable[]
}>()

function tableStatusClass(status: TableStatus): string {
  switch (status) {
    case 'Available':
      return 'bg-green-50 text-green-700 border border-green-200'
    case 'Occupied':
      return 'bg-red-50 text-red-700 border border-red-200'
    case 'Reserved':
      return 'bg-yellow-50 text-yellow-700 border border-yellow-200'
    default:
      return 'bg-gray-50 text-gray-700 border border-gray-200'
  }
}
</script>
