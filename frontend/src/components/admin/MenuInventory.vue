<template>
  <section class="bg-white rounded-2xl border border-gray-200">
    <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
      <h2 class="text-base font-semibold text-gray-900">Menu</h2>
      <div class="text-xs text-gray-500">Placeholder UI</div>
    </div>

    <div class="p-5 overflow-x-auto">
      <table class="min-w-full text-sm">
        <thead class="bg-gray-50 text-gray-600">
          <tr>
            <th class="text-left font-medium px-4 py-3">Item</th>
            <th class="text-left font-medium px-4 py-3">Category</th>
            <th class="text-right font-medium px-4 py-3">Price</th>
            <th class="text-right font-medium px-4 py-3">Qty</th>
            <th class="text-left font-medium px-4 py-3">Availability</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in items" :key="item.id" class="border-t border-gray-100">
            <td class="px-4 py-3 font-medium text-gray-900">{{ item.name }}</td>
            <td class="px-4 py-3 text-gray-700">{{ item.category }}</td>
            <td class="px-4 py-3 text-right font-medium text-gray-900">₹{{ item.price }}</td>
            <td class="px-4 py-3 text-right text-gray-700">{{ item.quantity }}</td>
            <td class="px-4 py-3">
              <span
                class="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium"
                :class="item.available ? 'bg-green-50 text-green-700 border border-green-200' : 'bg-gray-50 text-gray-700 border border-gray-200'"
              >
                {{ item.available ? 'Available' : 'Unavailable' }}
              </span>
            </td>
          </tr>

          <tr v-if="items.length === 0" class="border-t border-gray-100">
            <td colspan="5" class="px-4 py-6 text-center text-gray-500">No menu items to show</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>

<script setup lang="ts">
type MenuItem = {
  id: string
  name: string
  category: string
  price: string
  quantity: number
  available: boolean
}

defineProps<{
  items: MenuItem[]
}>()
</script>
