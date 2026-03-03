<template>
  <div class="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-purple-50 text-gray-800">
    <div class="flex flex-col md:flex-row">
      <AdminSidebar
        :sections="sections"
        :active-section-id="activeSectionId"
        @select="setActiveSection"
      />

      <div class="flex-1 min-w-0">
        <AdminTopbar :title="activeSectionLabel" subtitle="Restaurant management (frontend-only)" />

        <main class="px-6 py-6 max-w-7xl mx-auto">
          <section v-if="activeSectionId === 'dashboard'" class="space-y-6">
            <SummaryCards :cards="summaryCards" />
            <RecentOrdersTable :orders="recentOrders" />
          </section>

          <section v-else-if="activeSectionId === 'tables'" class="space-y-6">
            <TablesStatus :tables="tables" />
          </section>

          <section v-else-if="activeSectionId === 'menu'" class="space-y-6">
            <MenuInventory :items="menuItems" />
          </section>

          <section v-else class="space-y-6">
            <AdminPlaceholderPanel
              :title="activeSectionLabel"
              description="Section scaffolded for future extension."
            />
          </section>
        </main>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import AdminSidebar from '../../components/admin/AdminSidebar.vue'
import AdminTopbar from '../../components/admin/AdminTopbar.vue'
import SummaryCards from '../../components/admin/SummaryCards.vue'
import RecentOrdersTable from '../../components/admin/RecentOrdersTable.vue'
import TablesStatus from '../../components/admin/TablesStatus.vue'
import MenuInventory from '../../components/admin/MenuInventory.vue'
import AdminPlaceholderPanel from '../../components/admin/AdminPlaceholderPanel.vue'

type AdminSectionId =
  | 'dashboard'
  | 'orders'
  | 'menu'
  | 'staff'
  | 'tables'
  | 'payments'
  | 'settings'

type OrderStatus = 'Pending' | 'Preparing' | 'Ready' | 'Completed'
type RecentOrder = {
  id: string
  customerName: string
  status: OrderStatus
  amount: string
}

type TableStatus = 'Available' | 'Occupied' | 'Reserved'
type RestaurantTable = {
  number: number
  status: TableStatus
}

type MenuItem = {
  id: string
  name: string
  category: string
  price: string
  quantity: number
  available: boolean
}

const sections: Array<{ id: AdminSectionId; label: string }> = [
  { id: 'dashboard', label: 'Dashboard' },
  { id: 'orders', label: 'Orders' },
  { id: 'menu', label: 'Menu' },
  { id: 'staff', label: 'Staff' },
  { id: 'tables', label: 'Tables' },
  { id: 'payments', label: 'Payments' },
  { id: 'settings', label: 'Settings' }
]

const activeSectionId = ref<AdminSectionId>('dashboard')

const activeSectionLabel = computed(() => {
  return sections.find((s) => s.id === activeSectionId.value)?.label ?? 'Admin'
})

function setActiveSection(sectionId: string) {
  const allowed = sections.some((s) => s.id === sectionId)
  if (!allowed) return
  activeSectionId.value = sectionId as AdminSectionId
}

const summaryCards = computed(() => [
  { label: 'Total Orders', value: '1,284', helper: 'Last 30 days' },
  { label: 'Active Tables', value: '9', helper: 'Currently occupied' },
  { label: 'Revenue', value: '₹3,42,900', helper: 'Last 30 days' },
  { label: 'Staff Count', value: '14', helper: 'On roster' }
])

const recentOrders = computed<RecentOrder[]>(() => [
  { id: 'A1024', customerName: 'Aditi Sharma', status: 'Pending', amount: '780' },
  { id: 'A1023', customerName: 'Rahul Mehta', status: 'Preparing', amount: '1,120' },
  { id: 'A1022', customerName: 'Sara Khan', status: 'Ready', amount: '560' },
  { id: 'A1021', customerName: 'Vikram Singh', status: 'Completed', amount: '2,040' }
])

const tables = computed<RestaurantTable[]>(() => [
  { number: 1, status: 'Available' },
  { number: 2, status: 'Occupied' },
  { number: 3, status: 'Reserved' },
  { number: 4, status: 'Available' },
  { number: 5, status: 'Occupied' },
  { number: 6, status: 'Available' },
  { number: 7, status: 'Reserved' },
  { number: 8, status: 'Available' }
])

const menuItems = computed<MenuItem[]>(() => [
  {
    id: 'M-001',
    name: 'Margherita Pizza',
    category: 'Pizza',
    price: '399',
    quantity: 18,
    available: true
  },
  {
    id: 'M-002',
    name: 'Paneer Tikka',
    category: 'Starters',
    price: '289',
    quantity: 7,
    available: true
  },
  {
    id: 'M-003',
    name: 'Classic Cold Coffee',
    category: 'Beverages',
    price: '149',
    quantity: 0,
    available: false
  },
  {
    id: 'M-004',
    name: 'Veg Biryani',
    category: 'Mains',
    price: '319',
    quantity: 12,
    available: true
  }
])
</script>
