<template>
  <section class="bg-white rounded-2xl border border-gray-200">
    <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
      <h2 class="text-base font-semibold text-gray-900">Recent Orders</h2>
      <div class="text-xs text-gray-500">Dummy data</div>
    </div>

    <div class="overflow-x-auto">
      <table class="min-w-full text-sm">
        <thead class="bg-gray-50 text-gray-600">
          <tr>
            <th class="text-left font-medium px-5 py-3">Order ID</th>
            <th class="text-left font-medium px-5 py-3">Customer Name</th>
            <th class="text-left font-medium px-5 py-3">Order Status</th>
            <th class="text-right font-medium px-5 py-3">Amount</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="order in orders" :key="order.id" class="border-t border-gray-100">
            <td class="px-5 py-3 font-medium text-gray-900">#{{ order.id }}</td>
            <td class="px-5 py-3 text-gray-700">{{ order.customerName }}</td>
            <td class="px-5 py-3">
              <span
                class="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium"
                :class="statusClass(order.status)"
              >
                {{ order.status }}
              </span>
            </td>
            <td class="px-5 py-3 text-right font-medium text-gray-900">₹{{ order.amount }}</td>
          </tr>

          <tr v-if="orders.length === 0" class="border-t border-gray-100">
            <td colspan="4" class="px-5 py-6 text-center text-gray-500">No orders to show</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>

<script setup lang="ts">
type OrderStatus = 'Pending' | 'Preparing' | 'Ready' | 'Completed'

type RecentOrder = {
  id: string
  customerName: string
  status: OrderStatus
  amount: string
}

defineProps<{
  orders: RecentOrder[]
}>()

function statusClass(status: OrderStatus): string {
  switch (status) {
    case 'Pending':
      return 'bg-yellow-50 text-yellow-700 border border-yellow-200'
    case 'Preparing':
      return 'bg-blue-50 text-blue-700 border border-blue-200'
    case 'Ready':
      return 'bg-indigo-50 text-indigo-700 border border-indigo-200'
    case 'Completed':
      return 'bg-green-50 text-green-700 border border-green-200'
    default:
      return 'bg-gray-50 text-gray-700 border border-gray-200'
  }
}
</script>
