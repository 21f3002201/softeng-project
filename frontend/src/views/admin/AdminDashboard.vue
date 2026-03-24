<template>
  <div class="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-purple-50 text-gray-800">
    <div class="flex flex-col md:flex-row">
      <AdminSidebar
        :sections="sections"
        :active-section-id="activeSectionId"
        :role-label="sidebarRoleLabel"
        @select="setActiveSection"
      />

      <div class="flex-1 min-w-0">
        <AdminTopbar :title="activeSectionLabel" :subtitle="topbarSubtitle" />

        <main class="px-6 py-6 max-w-7xl mx-auto">
          <!-- DASHBOARD -->
          <section v-if="activeSectionId === 'dashboard'" class="space-y-6">
            <SummaryCards :cards="dashboardCards" />

            <section class="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div v-if="isAdmin" class="bg-white rounded-2xl border border-gray-200">
                <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
                  <h2 class="text-base font-semibold text-gray-900">Restaurant Ranking</h2>
                  <div class="text-xs text-gray-500">Dummy data</div>
                </div>

                <div class="overflow-x-auto">
                  <table class="min-w-full text-sm">
                    <thead class="bg-gray-50 text-gray-600">
                      <tr>
                        <th class="text-left font-medium px-5 py-3">Rank</th>
                        <th class="text-left font-medium px-5 py-3">Restaurant</th>
                        <th class="text-right font-medium px-5 py-3">Revenue</th>
                        <th class="text-right font-medium px-5 py-3">Orders</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-for="row in restaurantRanking" :key="row.id" class="border-t border-gray-100">
                        <td class="px-5 py-3 font-medium text-gray-900">{{ row.rank }}</td>
                        <td class="px-5 py-3 text-gray-700">{{ row.name }}</td>
                        <td class="px-5 py-3 text-right font-medium text-gray-900">₹{{ row.revenue }}</td>
                        <td class="px-5 py-3 text-right text-gray-700">{{ row.orders }}</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>

              <div class="bg-white rounded-2xl border border-gray-200" :class="!isAdmin ? 'lg:col-span-2' : ''">
                <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
                  <h2 class="text-base font-semibold text-gray-900">Graphs</h2>
                  <div class="text-xs text-gray-500">Placeholder</div>
                </div>

                <div class="p-5">
                  <div
                    class="h-64 rounded-xl border border-dashed border-gray-300 bg-gray-50 flex items-center justify-center text-sm text-gray-500"
                  >
                    Charts will appear here (API-driven later).
                  </div>
                </div>
              </div>
            </section>

            <section class="grid grid-cols-1 xl:grid-cols-3 gap-6">
              <div class="xl:col-span-2 bg-white rounded-2xl border border-gray-200">
                <div
                  class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 px-5 py-4 border-b border-gray-200"
                >
                  <h2 class="text-base font-semibold text-gray-900">Real-time Inventory</h2>

                  <div class="flex flex-wrap items-center gap-2">
                    <input
                      v-model="inventoryQuery"
                      type="search"
                      placeholder="Search items..."
                      class="w-56 px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                    />
                    <button
                      type="button"
                      class="px-3 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50"
                    >
                      Filter
                    </button>
                    <button
                      type="button"
                      class="px-3 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 transition"
                    >
                      + New Order
                    </button>
                  </div>
                </div>

                <div class="overflow-x-auto">
                  <table class="min-w-full text-sm">
                    <thead class="bg-gray-50 text-gray-600">
                      <tr>
                        <th class="text-left font-medium px-5 py-3">Item Name</th>
                        <th class="text-left font-medium px-5 py-3">Current Stock</th>
                        <th class="text-left font-medium px-5 py-3">Status</th>
                        <th class="text-left font-medium px-5 py-3">Reorder Level</th>
                        <th class="text-left font-medium px-5 py-3">Supplier</th>
                        <th class="text-right font-medium px-5 py-3">Actions</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr
                        v-for="item in inventoryFiltered"
                        :key="item.id"
                        class="border-t border-gray-100"
                      >
                        <td class="px-5 py-3 font-medium text-gray-900">{{ item.name }}</td>
                        <td class="px-5 py-3 text-gray-700">{{ item.stock }}</td>
                        <td class="px-5 py-3">
                          <span
                            class="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium"
                            :class="stockStatusClass(item.status)"
                          >
                            {{ item.status }}
                          </span>
                        </td>
                        <td class="px-5 py-3 text-gray-700">{{ item.reorderLevel }}</td>
                        <td class="px-5 py-3 text-gray-700">{{ item.supplier }}</td>
                        <td class="px-5 py-3 text-right">
                          <button type="button" class="text-indigo-700 hover:text-indigo-800 font-medium">
                            Reorder
                          </button>
                        </td>
                      </tr>

                      <tr v-if="inventoryFiltered.length === 0" class="border-t border-gray-100">
                        <td colspan="6" class="px-5 py-6 text-center text-gray-500">No items found</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>

              <div class="space-y-6">
                <RecentOrdersTable :orders="recentOrders" />
                <AdminPlaceholderPanel
                  title="Low Stock Alerts"
                  description="Alert center + email notifications will be wired later."
                />
              </div>
            </section>
          </section>

          <!-- RESTAURANTS (Owner) -->
          <section v-else-if="activeSectionId === 'restaurants'" class="space-y-6">
            <section v-if="!selectedRestaurantId" class="bg-white rounded-2xl border border-gray-200">
              <div
                class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 px-5 py-4 border-b border-gray-200"
              >
                <div>
                  <h2 class="text-base font-semibold text-gray-900">Restaurants</h2>
                  <p class="text-sm text-gray-500">List view (placeholder data)</p>
                </div>

                <input
                  v-model="restaurantQuery"
                  type="search"
                  placeholder="Search restaurants..."
                  class="w-full sm:w-72 px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                />
              </div>

              <div class="overflow-x-auto">
                <table class="min-w-full text-sm">
                  <thead class="bg-gray-50 text-gray-600">
                    <tr>
                      <th class="text-left font-medium px-5 py-3">Restaurant</th>
                      <th class="text-left font-medium px-5 py-3">City</th>
                      <th class="text-left font-medium px-5 py-3">Status</th>
                      <th class="text-right font-medium px-5 py-3">Revenue (30d)</th>
                      <th class="text-right font-medium px-5 py-3">Orders (30d)</th>
                      <th class="text-right font-medium px-5 py-3">Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr
                      v-for="r in restaurantsFiltered"
                      :key="r.id"
                      class="border-t border-gray-100"
                    >
                      <td class="px-5 py-3 font-medium text-gray-900">{{ r.name }}</td>
                      <td class="px-5 py-3 text-gray-700">{{ r.city }}</td>
                      <td class="px-5 py-3">
                        <span
                          class="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium"
                          :class="restaurantStatusClass(r.status)"
                        >
                          {{ r.status }}
                        </span>
                      </td>
                      <td class="px-5 py-3 text-right font-medium text-gray-900">₹{{ r.revenue30d }}</td>
                      <td class="px-5 py-3 text-right text-gray-700">{{ r.orders30d }}</td>
                      <td class="px-5 py-3 text-right">
                        <button
                          type="button"
                          class="text-indigo-700 hover:text-indigo-800 font-medium"
                          @click="openRestaurant(r.id)"
                        >
                          View
                        </button>
                      </td>
                    </tr>

                    <tr v-if="restaurantsFiltered.length === 0" class="border-t border-gray-100">
                      <td colspan="6" class="px-5 py-6 text-center text-gray-500">No restaurants found</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </section>

            <section v-else class="space-y-6">
              <section class="bg-white rounded-2xl border border-gray-200 p-5">
                <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
                  <div>
                    <div class="text-xs text-gray-500">Restaurant</div>
                    <h2 class="text-lg font-semibold text-gray-900">{{ selectedRestaurantName }}</h2>
                    <p class="text-sm text-gray-500">ID: {{ selectedRestaurantId }}</p>
                  </div>

                  <div class="flex items-center gap-2">
                    <button
                      type="button"
                      class="px-3 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50"
                      @click="selectedRestaurantId = null"
                    >
                      Back
                    </button>
                    <button
                      type="button"
                      class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 transition"
                      @click="goToRevenue"
                    >
                      View Revenue Report
                    </button>
                  </div>
                </div>
              </section>

              <SummaryCards :cards="selectedRestaurantCards" />

              <section class="bg-white rounded-2xl border border-gray-200">
                <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
                  <h3 class="text-base font-semibold text-gray-900">Sales Overview</h3>
                  <div class="text-xs text-gray-500">Placeholder graph</div>
                </div>

                <div class="p-5">
                  <div
                    class="h-72 rounded-xl border border-dashed border-gray-300 bg-gray-50 flex items-center justify-center text-sm text-gray-500"
                  >
                    Sales chart will appear here (API-driven later).
                  </div>
                </div>
              </section>
            </section>
          </section>

          <!-- REVENUE / REPORT (Owner) -->
          <section v-else-if="activeSectionId === 'revenue'" class="space-y-6">
            <section class="bg-white rounded-2xl border border-gray-200">
              <div
                class="flex flex-col md:flex-row md:items-center md:justify-between gap-3 px-5 py-4 border-b border-gray-200"
              >
                <div>
                  <h2 class="text-base font-semibold text-gray-900">Revenue / Report</h2>
                  <p class="text-sm text-gray-500">{{ revenueSubtitle }}</p>
                </div>

                <div class="flex flex-wrap items-center gap-2">
                  <select
                    v-model="revenuePeriod"
                    class="px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm"
                  >
                    <option value="7d">Last 7 days</option>
                    <option value="30d">Last 30 days</option>
                    <option value="90d">Last 90 days</option>
                  </select>
                  <button
                    type="button"
                    class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 transition"
                  >
                    Export
                  </button>
                </div>
              </div>

              <div class="p-5">
                <div
                  class="h-64 rounded-xl border border-dashed border-gray-300 bg-gray-50 flex items-center justify-center text-sm text-gray-500"
                >
                  Revenue graph placeholder
                </div>
              </div>
            </section>

            <section class="bg-white rounded-2xl border border-gray-200">
              <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
                <h3 class="text-base font-semibold text-gray-900">Bills Table (Read-only)</h3>
                <div class="text-xs text-gray-500">From bill records</div>
              </div>

              <div class="overflow-x-auto">
                <table class="min-w-full text-sm">
                  <thead class="bg-gray-50 text-gray-600">
                    <tr>
                      <th class="text-left font-medium px-5 py-3">Date</th>
                      <th class="text-right font-medium px-5 py-3">Orders</th>
                      <th class="text-right font-medium px-5 py-3">Gross</th>
                      <th class="text-right font-medium px-5 py-3">Tax</th>
                      <th class="text-right font-medium px-5 py-3">Net</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="row in revenueReportRows" :key="row.date" class="border-t border-gray-100">
                      <td class="px-5 py-3 font-medium text-gray-900">{{ row.date }}</td>
                      <td class="px-5 py-3 text-right text-gray-700">{{ row.orders }}</td>
                      <td class="px-5 py-3 text-right font-medium text-gray-900">₹{{ row.gross }}</td>
                      <td class="px-5 py-3 text-right text-gray-700">₹{{ row.tax }}</td>
                      <td class="px-5 py-3 text-right font-semibold text-gray-900">₹{{ row.net }}</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </section>
          </section>

          <!-- INVENTORY + ALERTS (Manager) -->
          <section v-else-if="activeSectionId === 'inventory'" class="space-y-6">
            <SummaryCards :cards="inventoryCards" />

            <section class="bg-white rounded-2xl border border-gray-200">
              <div
                class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 px-5 py-4 border-b border-gray-200"
              >
                <div>
                  <h2 class="text-base font-semibold text-gray-900">Inventory</h2>
                  <p class="text-sm text-gray-500">Inventory management • CRUD</p>
                </div>

                <div class="flex flex-wrap items-center gap-2">
                  <button
                    type="button"
                    class="px-3 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 transition"
                    @click="openNewInventoryItem"
                  >
                    + Add Item
                  </button>
                  <input
                    v-model="inventoryQuery"
                    type="search"
                    placeholder="Search items..."
                    class="w-56 px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                  />
                  <button
                    type="button"
                    class="px-3 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50"
                  >
                    Filter
                  </button>
                </div>
              </div>

              <div class="overflow-x-auto">
                <table class="min-w-full text-sm">
                  <thead class="bg-gray-50 text-gray-600">
                    <tr>
                      <th class="text-left font-medium px-5 py-3">Item Name</th>
                      <th class="text-left font-medium px-5 py-3">Current Stock</th>
                      <th class="text-left font-medium px-5 py-3">Status</th>
                      <th class="text-left font-medium px-5 py-3">Reorder Level</th>
                      <th class="text-left font-medium px-5 py-3">Supplier</th>
                      <th class="text-right font-medium px-5 py-3">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="item in inventoryFiltered" :key="item.id" class="border-t border-gray-100">
                      <td class="px-5 py-3 font-medium text-gray-900">{{ item.name }}</td>
                      <td class="px-5 py-3 text-gray-700">{{ item.stock }}</td>
                      <td class="px-5 py-3">
                        <span
                          class="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium"
                          :class="stockStatusClass(item.status)"
                        >
                          {{ item.status }}
                        </span>
                      </td>
                      <td class="px-5 py-3 text-gray-700">{{ item.reorderLevel }}</td>
                      <td class="px-5 py-3 text-gray-700">{{ item.supplier }}</td>
                      <td class="px-5 py-3 text-right">
                        <div class="inline-flex items-center gap-3">
                          <button
                            type="button"
                            class="text-indigo-700 hover:text-indigo-800 font-medium"
                            @click="openEditInventoryItem(item.id)"
                          >
                            Edit
                          </button>
                          <button
                            type="button"
                            class="text-red-600 hover:text-red-700 font-medium"
                            @click="deleteInventoryItem(item.id)"
                          >
                            Delete
                          </button>
                        </div>
                      </td>
                    </tr>

                    <tr v-if="inventoryFiltered.length === 0" class="border-t border-gray-100">
                      <td colspan="6" class="px-5 py-6 text-center text-gray-500">No items found</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </section>

            <section class="bg-white rounded-2xl border border-gray-200">
              <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
                <h2 class="text-base font-semibold text-gray-900">Alerts</h2>
                <div class="text-xs text-gray-500">Low stock + critical (placeholder)</div>
              </div>

              <div class="p-5">
                <ul class="space-y-3">
                  <li
                    v-for="a in inventoryAlerts"
                    :key="a.id"
                    class="rounded-xl border border-gray-200 p-4 flex items-start justify-between"
                  >
                    <div>
                      <div class="font-medium text-gray-900">{{ a.title }}</div>
                      <div class="mt-1 text-sm text-gray-600">{{ a.detail }}</div>
                    </div>
                    <span
                      class="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium"
                      :class="alertClass(a.level)"
                    >
                      {{ a.level }}
                    </span>
                  </li>
                </ul>
              </div>
            </section>

            <div v-if="isInventoryModalOpen" class="fixed inset-0 z-50">
              <div class="absolute inset-0 bg-black/40" @click="closeInventoryModal" />
              <div class="relative mx-auto mt-20 w-[92%] max-w-2xl">
                <div class="bg-white rounded-2xl border border-gray-200 overflow-hidden">
                  <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
                    <h3 class="text-base font-semibold text-gray-900">
                      {{ inventoryDraft.id ? 'Edit Inventory Item' : 'Add Inventory Item' }}
                    </h3>
                    <button
                      type="button"
                      class="px-3 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50"
                      @click="closeInventoryModal"
                    >
                      Close
                    </button>
                  </div>

                  <div class="p-5 grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div class="sm:col-span-2">
                      <label class="block text-xs font-medium text-gray-600">Item Name</label>
                      <input
                        v-model="inventoryDraft.name"
                        type="text"
                        class="mt-1 w-full px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                        placeholder="Item name"
                      />
                    </div>

                    <div>
                      <label class="block text-xs font-medium text-gray-600">Current Stock</label>
                      <input
                        v-model="inventoryDraft.stock"
                        type="text"
                        class="mt-1 w-full px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                        placeholder="e.g., 10 kg"
                      />
                    </div>

                    <div>
                      <label class="block text-xs font-medium text-gray-600">Reorder Level</label>
                      <input
                        v-model="inventoryDraft.reorderLevel"
                        type="text"
                        class="mt-1 w-full px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                        placeholder="e.g., 5 kg"
                      />
                    </div>

                    <div>
                      <label class="block text-xs font-medium text-gray-600">Supplier</label>
                      <input
                        v-model="inventoryDraft.supplier"
                        type="text"
                        class="mt-1 w-full px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                        placeholder="Supplier"
                      />
                    </div>

                    <div>
                      <label class="block text-xs font-medium text-gray-600">Status</label>
                      <select
                        v-model="inventoryDraft.status"
                        class="mt-1 w-full px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm"
                      >
                        <option value="In Stock">In Stock</option>
                        <option value="Low Stock">Low Stock</option>
                        <option value="Critical">Critical</option>
                      </select>
                    </div>
                  </div>

                  <div class="px-5 py-4 border-t border-gray-200 flex items-center justify-end gap-2">
                    <button
                      type="button"
                      class="px-4 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50"
                      @click="closeInventoryModal"
                    >
                      Cancel
                    </button>
                    <button
                      type="button"
                      class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 transition"
                      @click="saveInventoryItem"
                    >
                      Save
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </section>

          <!-- MENU MANAGEMENT (Manager) -->
          <section v-else-if="activeSectionId === 'menu'" class="space-y-6">
            <section class="grid grid-cols-1 lg:grid-cols-12 gap-6">
              <div class="bg-white rounded-2xl border border-gray-200 lg:col-span-4 xl:col-span-3">
                <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
                  <h2 class="text-base font-semibold text-gray-900">Categories</h2>
                  <button
                    type="button"
                    class="px-3 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 transition"
                    @click="addCategory"
                  >
                    + New
                  </button>
                </div>

                <div class="p-4 space-y-3">
                  <div
                    v-for="cat in categories"
                    :key="cat.id"
                    class="rounded-xl border p-3 transition"
                    :class="
                      cat.id === selectedCategoryId
                        ? 'border-indigo-200 bg-indigo-50/40'
                        : 'border-gray-200 hover:bg-gray-50'
                    "
                  >
                    <button
                      type="button"
                      class="w-full flex items-center justify-between gap-3"
                      @click="selectedCategoryId = cat.id"
                    >
                      <span
                        class="text-sm font-semibold"
                        :class="cat.id === selectedCategoryId ? 'text-indigo-700' : 'text-gray-900'"
                      >
                        {{ cat.name }}
                      </span>
                      <span
                        class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium"
                        :class="
                          cat.id === selectedCategoryId
                            ? 'bg-indigo-100 text-indigo-700'
                            : 'bg-gray-100 text-gray-700'
                        "
                      >
                        {{ dishCount(cat.id) }}
                      </span>
                    </button>

                    <div class="mt-3 flex items-center justify-end gap-2">
                      <button
                        type="button"
                        class="px-2.5 py-1 rounded-lg border border-gray-300 text-xs text-gray-700 hover:bg-gray-50"
                        @click="renameCategory(cat.id)"
                      >
                        Rename
                      </button>
                      <button
                        type="button"
                        class="px-2.5 py-1 rounded-lg border border-gray-300 text-xs text-gray-700 hover:bg-gray-50"
                        @click="deleteCategory(cat.id)"
                      >
                        Delete
                      </button>
                    </div>
                  </div>
                </div>
              </div>

              <div class="bg-white rounded-2xl border border-gray-200 lg:col-span-8 xl:col-span-9">
                <div
                  class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 px-5 py-4 border-b border-gray-200"
                >
                  <div>
                    <h2 class="text-base font-semibold text-gray-900">Menu</h2>
                    <p class="text-sm text-gray-500">
                      Category: <span class="font-medium text-gray-700">{{ selectedCategoryName }}</span>
                      • {{ filteredDishes.length }} item(s)
                    </p>
                  </div>

                  <div class="flex flex-wrap items-center gap-2">
                    <div class="inline-flex rounded-lg border border-gray-300 overflow-hidden">
                      <button
                        type="button"
                        class="px-3 py-2 text-sm"
                        :class="vegFilter === 'all' ? 'bg-indigo-50 text-indigo-700' : 'bg-white text-gray-700 hover:bg-gray-50'"
                        @click="vegFilter = 'all'"
                      >
                        All
                      </button>
                      <button
                        type="button"
                        class="px-3 py-2 text-sm"
                        :class="vegFilter === 'veg' ? 'bg-indigo-50 text-indigo-700' : 'bg-white text-gray-700 hover:bg-gray-50'"
                        @click="vegFilter = 'veg'"
                      >
                        Veg
                      </button>
                      <button
                        type="button"
                        class="px-3 py-2 text-sm"
                        :class="vegFilter === 'nonveg' ? 'bg-indigo-50 text-indigo-700' : 'bg-white text-gray-700 hover:bg-gray-50'"
                        @click="vegFilter = 'nonveg'"
                      >
                        Non-Veg
                      </button>
                    </div>

                    <input
                      v-model="menuQuery"
                      type="search"
                      placeholder="Search dishes..."
                      class="w-full sm:w-56 px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                    />
                  </div>
                </div>

                <div class="p-5">
                  <div class="grid gap-4 [grid-template-columns:repeat(auto-fit,minmax(220px,1fr))]">
                    <button
                      v-for="dish in filteredDishes"
                      :key="dish.id"
                      type="button"
                      class="rounded-2xl border border-gray-200 bg-white p-4 text-left transition hover:bg-gray-50 hover:border-indigo-200"
                      @click="openEditDish(dish.id)"
                    >
                      <div class="text-sm font-semibold text-gray-900">{{ dish.name }}</div>
                      <div class="mt-2 text-sm font-semibold text-gray-900">₹{{ dish.price }}</div>
                      <div class="mt-3">
                        <span
                          class="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium"
                          :class="dish.isVeg ? 'bg-green-50 text-green-700 border border-green-200' : 'bg-red-50 text-red-700 border border-red-200'"
                        >
                          {{ dish.isVeg ? 'Veg' : 'Non-Veg' }}
                        </span>
                      </div>
                    </button>

                    <button
                      type="button"
                      class="rounded-2xl border-2 border-dashed border-gray-300 bg-white p-4 flex flex-col items-center justify-center text-gray-700 hover:bg-gray-50 hover:border-indigo-300 transition"
                      @click="openNewDish"
                    >
                      <div class="text-3xl leading-none text-indigo-700">+</div>
                      <div class="mt-2 text-sm font-semibold text-gray-900">Add Dish</div>
                    </button>
                  </div>
                </div>
              </div>
            </section>

            <!-- Modal -->
            <div v-if="isDishModalOpen" class="fixed inset-0 z-50">
              <div class="absolute inset-0 bg-black/40" @click="closeDishModal" />

              <div class="relative mx-auto mt-10 w-[92%] max-w-4xl">
                <div class="bg-white rounded-2xl border border-gray-200 overflow-hidden">
                  <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
                    <div>
                      <h3 class="text-base font-semibold text-gray-900">
                        {{ dishDraft.id ? 'Update Dish' : 'New Dish' }}
                      </h3>
                      <p class="text-sm text-gray-500">Menu - Update/New dish popup (placeholder)</p>
                    </div>

                    <button
                      type="button"
                      class="px-3 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50"
                      @click="closeDishModal"
                    >
                      Close
                    </button>
                  </div>

                  <div class="p-5 grid grid-cols-1 lg:grid-cols-3 gap-6">
                    <div class="lg:col-span-1">
                      <div
                        class="rounded-2xl border border-dashed border-gray-300 bg-gray-50 h-56 flex items-center justify-center text-sm text-gray-500"
                      >
                        Image
                      </div>

                      <div class="mt-4 space-y-2">
                        <div class="text-xs text-gray-500">Veg / Non-Veg</div>
                        <div class="inline-flex rounded-lg border border-gray-300 overflow-hidden">
                          <button
                            type="button"
                            class="px-3 py-2 text-sm"
                            :class="dishDraft.isVeg ? 'bg-indigo-50 text-indigo-700' : 'bg-white text-gray-700 hover:bg-gray-50'"
                            @click="dishDraft.isVeg = true"
                          >
                            Veg
                          </button>
                          <button
                            type="button"
                            class="px-3 py-2 text-sm"
                            :class="!dishDraft.isVeg ? 'bg-indigo-50 text-indigo-700' : 'bg-white text-gray-700 hover:bg-gray-50'"
                            @click="dishDraft.isVeg = false"
                          >
                            Non-Veg
                          </button>
                        </div>
                      </div>
                    </div>

                    <div class="lg:col-span-2 space-y-4">
                      <div>
                        <label class="block text-xs font-medium text-gray-600">Dish Name</label>
                        <input
                          v-model="dishDraft.name"
                          type="text"
                          class="mt-1 w-full px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                          placeholder="Dish Name"
                        />
                      </div>

                      <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
                        <div>
                          <label class="block text-xs font-medium text-gray-600">Cost</label>
                          <input
                            v-model.number="dishDraft.cost"
                            type="number"
                            min="0"
                            class="mt-1 w-full px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                          />
                        </div>
                        <div>
                          <label class="block text-xs font-medium text-gray-600">Price</label>
                          <input
                            v-model.number="dishDraft.price"
                            type="number"
                            min="0"
                            class="mt-1 w-full px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                          />
                        </div>
                        <div>
                          <label class="block text-xs font-medium text-gray-600">Margin</label>
                          <div
                            class="mt-1 px-3 py-2 rounded-lg border border-gray-200 bg-gray-50 text-sm text-gray-700"
                          >
                            {{ dishMarginLabel }}
                          </div>
                        </div>
                      </div>

                      <div class="bg-white rounded-2xl border border-gray-200">
                        <div class="flex items-center justify-between px-4 py-3 border-b border-gray-200">
                          <div>
                            <div class="text-sm font-semibold text-gray-900">Raw materials required</div>
                            <div class="text-xs text-gray-500">Ingredients + quantities (placeholder)</div>
                          </div>
                          <button
                            type="button"
                            class="px-3 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50"
                            @click="addDishIngredient"
                          >
                            + Add
                          </button>
                        </div>

                        <div class="overflow-x-auto">
                          <table class="min-w-full text-sm">
                            <thead class="bg-gray-50 text-gray-600">
                              <tr>
                                <th class="text-left font-medium px-4 py-3">Raw material name</th>
                                <th class="text-left font-medium px-4 py-3">Quantity</th>
                                <th class="text-right font-medium px-4 py-3">Action</th>
                              </tr>
                            </thead>
                            <tbody>
                              <tr
                                v-for="(ing, idx) in dishDraft.ingredients"
                                :key="idx"
                                class="border-t border-gray-100"
                              >
                                <td class="px-4 py-3">
                                  <input
                                    v-model="ing.name"
                                    type="text"
                                    class="w-full px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                                    placeholder="e.g., Tomato"
                                  />
                                </td>
                                <td class="px-4 py-3">
                                  <input
                                    v-model="ing.quantity"
                                    type="text"
                                    class="w-full px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                                    placeholder="e.g., 200 g"
                                  />
                                </td>
                                <td class="px-4 py-3 text-right">
                                  <button
                                    type="button"
                                    class="text-sm text-gray-700 hover:text-gray-900"
                                    @click="removeDishIngredient(idx)"
                                  >
                                    Remove
                                  </button>
                                </td>
                              </tr>

                              <tr v-if="dishDraft.ingredients.length === 0" class="border-t border-gray-100">
                                <td colspan="3" class="px-4 py-6 text-center text-gray-500">
                                  No raw materials added
                                </td>
                              </tr>
                            </tbody>
                          </table>
                        </div>
                      </div>

                      <div class="flex items-center justify-end gap-2">
                        <button
                          type="button"
                          class="px-4 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50"
                          @click="closeDishModal"
                        >
                          Cancel
                        </button>
                        <button
                          type="button"
                          class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 transition"
                          @click="saveDish"
                        >
                          Save
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </section>

          <!-- STAFF & SHIFTS (Manager) -->
          <section v-else-if="activeSectionId === 'staff'" class="space-y-6">
            <SummaryCards :cards="staffCards" />

            <section class="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div class="bg-white rounded-2xl border border-gray-200">
                <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
                  <h2 class="text-base font-semibold text-gray-900">Staff</h2>
                  <button
                    type="button"
                    class="px-3 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 transition"
                    @click="openNewStaff"
                  >
                    + Add Staff
                  </button>
                </div>

                <div class="overflow-x-auto">
                  <table class="min-w-full text-sm">
                    <thead class="bg-gray-50 text-gray-600">
                      <tr>
                        <th class="text-left font-medium px-5 py-3">Name</th>
                        <th class="text-left font-medium px-5 py-3">Role</th>
                        <th class="text-left font-medium px-5 py-3">Status</th>
                        <th class="text-left font-medium px-5 py-3">Email</th>
                        <th class="text-right font-medium px-5 py-3">Actions</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-for="s in staff" :key="s.id" class="border-t border-gray-100">
                        <td class="px-5 py-3 font-medium text-gray-900">{{ s.name }}</td>
                        <td class="px-5 py-3 text-gray-700">{{ s.role }}</td>
                        <td class="px-5 py-3">
                          <span
                            class="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium"
                            :class="staffStatusClass(s.status)"
                          >
                            {{ s.status }}
                          </span>
                        </td>
                        <td class="px-5 py-3 text-gray-700">{{ s.email }}</td>
                        <td class="px-5 py-3 text-right">
                          <div class="inline-flex items-center gap-3">
                            <button
                              type="button"
                              class="text-indigo-700 hover:text-indigo-800 font-medium"
                              @click="openEditStaff(s.id)"
                            >
                              Edit
                            </button>
                            <button
                              type="button"
                              class="text-red-600 hover:text-red-700 font-medium"
                              @click="deleteStaff(s.id)"
                            >
                              Delete
                            </button>
                          </div>
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>

              <div class="bg-white rounded-2xl border border-gray-200">
                <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
                  <h2 class="text-base font-semibold text-gray-900">Shifts</h2>
                  <button
                    type="button"
                    class="px-3 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50"
                    @click="openNewShift"
                  >
                    + Create Shift
                  </button>
                </div>

                <div class="overflow-x-auto">
                  <table class="min-w-full text-sm">
                    <thead class="bg-gray-50 text-gray-600">
                      <tr>
                        <th class="text-left font-medium px-5 py-3">Date</th>
                        <th class="text-left font-medium px-5 py-3">Time</th>
                        <th class="text-left font-medium px-5 py-3">Assigned</th>
                        <th class="text-left font-medium px-5 py-3">Type</th>
                        <th class="text-right font-medium px-5 py-3">Actions</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-for="shift in shifts" :key="shift.id" class="border-t border-gray-100">
                        <td class="px-5 py-3 font-medium text-gray-900">{{ shift.date }}</td>
                        <td class="px-5 py-3 text-gray-700">{{ shift.time }}</td>
                        <td class="px-5 py-3 text-gray-700">{{ shift.assigned }}</td>
                        <td class="px-5 py-3">
                          <span
                            class="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium bg-indigo-50 text-indigo-700 border border-indigo-200"
                          >
                            {{ shift.type }}
                          </span>
                        </td>
                        <td class="px-5 py-3 text-right">
                          <div class="inline-flex items-center gap-3">
                            <button
                              type="button"
                              class="text-indigo-700 hover:text-indigo-800 font-medium"
                              @click="openEditShift(shift.id)"
                            >
                              Edit
                            </button>
                            <button
                              type="button"
                              class="text-red-600 hover:text-red-700 font-medium"
                              @click="deleteShift(shift.id)"
                            >
                              Delete
                            </button>
                          </div>
                        </td>
                      </tr>

                      <tr v-if="shifts.length === 0" class="border-t border-gray-100">
                        <td colspan="5" class="px-5 py-6 text-center text-gray-500">No shifts</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>
            </section>

            <div v-if="isStaffModalOpen" class="fixed inset-0 z-50">
              <div class="absolute inset-0 bg-black/40" @click="closeStaffModal" />
              <div class="relative mx-auto mt-20 w-[92%] max-w-2xl">
                <div class="bg-white rounded-2xl border border-gray-200 overflow-hidden">
                  <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
                    <h3 class="text-base font-semibold text-gray-900">
                      {{ staffDraft.id ? 'Edit Staff Member' : 'Add Staff Member' }}
                    </h3>
                    <button
                      type="button"
                      class="px-3 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50"
                      @click="closeStaffModal"
                    >
                      Close
                    </button>
                  </div>

                  <div class="p-5 grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div>
                      <label class="block text-xs font-medium text-gray-600">Name</label>
                      <input
                        v-model="staffDraft.name"
                        type="text"
                        class="mt-1 w-full px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                        placeholder="Full name"
                      />
                    </div>

                    <div>
                      <label class="block text-xs font-medium text-gray-600">Email</label>
                      <input
                        v-model="staffDraft.email"
                        type="email"
                        class="mt-1 w-full px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                        placeholder="name@example.com"
                      />
                    </div>

                    <div>
                      <label class="block text-xs font-medium text-gray-600">Role</label>
                      <select
                        v-model="staffDraft.role"
                        class="mt-1 w-full px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm"
                      >
                        <option value="Manager">Manager</option>
                        <option value="Waitstaff">Waitstaff</option>
                        <option value="Kitchen">Kitchen</option>
                        <option value="Cashier">Cashier</option>
                      </select>
                    </div>

                    <div>
                      <label class="block text-xs font-medium text-gray-600">Status</label>
                      <select
                        v-model="staffDraft.status"
                        class="mt-1 w-full px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm"
                      >
                        <option value="Online">Online</option>
                        <option value="Offline">Offline</option>
                        <option value="On Leave">On Leave</option>
                      </select>
                    </div>
                  </div>

                  <div class="px-5 py-4 border-t border-gray-200 flex items-center justify-end gap-2">
                    <button
                      type="button"
                      class="px-4 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50"
                      @click="closeStaffModal"
                    >
                      Cancel
                    </button>
                    <button
                      type="button"
                      class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 transition"
                      @click="saveStaff"
                    >
                      Save
                    </button>
                  </div>
                </div>
              </div>
            </div>

            <div v-if="isShiftModalOpen" class="fixed inset-0 z-50">
              <div class="absolute inset-0 bg-black/40" @click="closeShiftModal" />
              <div class="relative mx-auto mt-20 w-[92%] max-w-2xl">
                <div class="bg-white rounded-2xl border border-gray-200 overflow-hidden">
                  <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
                    <h3 class="text-base font-semibold text-gray-900">
                      {{ shiftDraft.id ? 'Edit Shift' : 'Create Shift' }}
                    </h3>
                    <button
                      type="button"
                      class="px-3 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50"
                      @click="closeShiftModal"
                    >
                      Close
                    </button>
                  </div>

                  <div class="p-5 grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div>
                      <label class="block text-xs font-medium text-gray-600">Date</label>
                      <input
                        v-model="shiftDraft.date"
                        type="date"
                        class="mt-1 w-full px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                      />
                    </div>

                    <div>
                      <label class="block text-xs font-medium text-gray-600">Time</label>
                      <input
                        v-model="shiftDraft.time"
                        type="text"
                        class="mt-1 w-full px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                        placeholder="e.g., 10:00 - 18:00"
                      />
                    </div>

                    <div>
                      <label class="block text-xs font-medium text-gray-600">Assigned</label>
                      <input
                        v-model="shiftDraft.assigned"
                        type="text"
                        class="mt-1 w-full px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                        placeholder="Staff name"
                      />
                    </div>

                    <div>
                      <label class="block text-xs font-medium text-gray-600">Type</label>
                      <select
                        v-model="shiftDraft.type"
                        class="mt-1 w-full px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm"
                      >
                        <option value="Morning">Morning</option>
                        <option value="Evening">Evening</option>
                        <option value="Full Day">Full Day</option>
                      </select>
                    </div>
                  </div>

                  <div class="px-5 py-4 border-t border-gray-200 flex items-center justify-end gap-2">
                    <button
                      type="button"
                      class="px-4 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50"
                      @click="closeShiftModal"
                    >
                      Cancel
                    </button>
                    <button
                      type="button"
                      class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 transition"
                      @click="saveShift"
                    >
                      Save
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </section>

          <!-- TABLES & ORDERS (Manager) -->
          <section v-else-if="activeSectionId === 'tables'" class="space-y-6">
            <section class="bg-white rounded-2xl border border-gray-200">
              <div class="px-5 py-4 border-b border-gray-200">
                <h2 class="text-base font-semibold text-gray-900">Tables & Orders</h2>
                <p class="text-sm text-gray-500">Select a table to take orders or update status (placeholder).</p>
              </div>

              <div class="p-5 grid grid-cols-1 lg:grid-cols-3 gap-6">
                <div class="lg:col-span-2">
                  <div class="grid grid-cols-2 sm:grid-cols-3 xl:grid-cols-4 gap-4">
                    <button
                      v-for="table in tables"
                      :key="table.id"
                      type="button"
                      class="rounded-2xl border p-5 text-left transition"
                      :class="tableCardClass(table)"
                      @click="selectTable(table.id)"
                    >
                      <div class="flex items-start justify-between">
                        <div class="text-sm font-semibold text-gray-900">{{ table.id }}</div>
                        <div class="text-xs text-gray-500">{{ table.seats }} seats</div>
                      </div>

                      <div class="mt-8 text-xs text-gray-500 uppercase tracking-wide">Status</div>
                      <div class="mt-2">
                        <span
                          class="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium"
                          :class="tableStatusClass(table.status)"
                        >
                          {{ table.status }}
                        </span>
                      </div>

                      <div class="mt-3 text-xs text-gray-500">Guests: {{ table.guests ?? 0 }}</div>
                    </button>
                  </div>
                </div>

                <div class="bg-gray-50 rounded-2xl border border-gray-200 p-5">
                  <div class="flex items-center justify-between">
                    <h3 class="text-base font-semibold text-gray-900">Selected Table</h3>
                    <button
                      v-if="selectedTable"
                      type="button"
                      class="text-sm text-indigo-700 hover:text-indigo-800 font-medium"
                      @click="clearSelection"
                    >
                      Clear
                    </button>
                  </div>

                  <div v-if="!selectedTable" class="mt-6 text-sm text-gray-500">
                    No table selected. Click a table card.
                  </div>

                  <div v-else class="mt-5 space-y-4">
                    <div class="rounded-xl bg-white border border-gray-200 p-4">
                      <div class="flex items-center justify-between">
                        <div class="font-medium text-gray-900">{{ selectedTable.id }}</div>
                        <span
                          class="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium"
                          :class="tableStatusClass(selectedTable.status)"
                        >
                          {{ selectedTable.status }}
                        </span>
                      </div>
                      <div class="mt-2 text-sm text-gray-600">
                        Guests: {{ selectedTable.guests ?? 0 }} • Seats: {{ selectedTable.seats }}
                      </div>
                    </div>

                    <div class="rounded-xl bg-white border border-gray-200 p-4">
                      <div class="flex items-center justify-between">
                        <div class="font-medium text-gray-900">Active Order</div>
                        <button
                          type="button"
                          class="px-3 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 transition"
                        >
                          Create / Update
                        </button>
                      </div>

                      <div v-if="orderItems.length === 0" class="mt-4 text-sm text-gray-500">
                        No active order for this table.
                      </div>

                      <ul v-else class="mt-3 space-y-2 text-sm">
                        <li
                          v-for="item in orderItems"
                          :key="item.name"
                          class="flex items-center justify-between"
                        >
                          <span class="text-gray-700">{{ item.qty }}× {{ item.name }}</span>
                          <span class="font-medium text-gray-900">₹{{ item.total }}</span>
                        </li>
                      </ul>

                      <div
                        v-if="orderItems.length > 0"
                        class="mt-4 pt-3 border-t border-gray-100 flex items-center justify-between text-sm"
                      >
                        <span class="text-gray-600">Total</span>
                        <span class="font-semibold text-gray-900">₹{{ orderTotal }}</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </section>
          </section>

          <!-- KITCHEN DISPLAY (Manager) -->
          <section v-else-if="activeSectionId === 'kitchen'" class="space-y-6">
            <section class="bg-white rounded-2xl border border-gray-200">
              <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
                <h2 class="text-base font-semibold text-gray-900">Kitchen Display</h2>
                <div class="text-xs text-gray-500">Read-only from orders table</div>
              </div>

              <div class="p-5 grid grid-cols-1 lg:grid-cols-2 gap-4">
                <div
                  v-for="order in kitchenOrders"
                  :key="order.id"
                  class="rounded-2xl border border-gray-200 p-5 bg-gradient-to-br from-white to-indigo-50/40"
                >
                  <div class="flex items-start justify-between">
                    <div>
                      <div class="text-sm font-semibold text-gray-900">#{{ order.id }}</div>
                      <div class="mt-1 text-sm text-gray-600">Table {{ order.table }} • {{ order.age }}</div>
                    </div>
                    <span
                      class="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium"
                      :class="kitchenStatusClass(order.status)"
                    >
                      {{ order.status }}
                    </span>
                  </div>

                  <ul class="mt-4 space-y-2 text-sm">
                    <li v-for="item in order.items" :key="item.name" class="flex items-start gap-3">
                      <span
                        class="inline-flex items-center justify-center w-9 h-6 rounded-md bg-gray-900/5 text-gray-700 text-xs font-semibold shrink-0"
                        >{{ item.qty }}x</span
                      >
                      <div class="min-w-0">
                        <div class="text-gray-800">{{ item.name }}</div>
                        <div v-if="item.note" class="text-xs text-gray-500">Note: {{ item.note }}</div>
                      </div>
                    </li>
                  </ul>

                  <div class="mt-5 text-right text-xs text-gray-500">
                    Status updates are handled by kitchen workflow.
                  </div>
                </div>
              </div>
            </section>
          </section>

          <!-- CASHIER & BILLING (Manager) -->
          <section v-else-if="activeSectionId === 'cashier'" class="space-y-6">
            <section class="grid grid-cols-1 xl:grid-cols-3 gap-6">
              <div class="xl:col-span-2 space-y-6">
                <div class="bg-white rounded-2xl border border-gray-200">
                  <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
                    <h2 class="text-base font-semibold text-gray-900">Active Tables</h2>
                    <button
                      type="button"
                      class="px-3 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50"
                    >
                      New Reservation
                    </button>
                  </div>

                  <div class="p-5">
                    <div class="grid grid-cols-4 sm:grid-cols-6 lg:grid-cols-8 gap-3">
                      <button
                        v-for="t in cashierTables"
                        :key="t.id"
                        type="button"
                        class="rounded-xl border p-3 text-center transition"
                        :class="tableTileClass(t)"
                        @click="selectCashierTable(t.id)"
                      >
                        <div class="text-sm font-semibold">{{ t.id }}</div>
                        <div
                          class="mt-1 text-[11px]"
                          :class="t.status === 'Occupied' ? 'text-green-700' : 'text-gray-500'"
                        >
                          {{ t.status }}
                        </div>
                      </button>
                    </div>
                  </div>
                </div>

                <div class="bg-white rounded-2xl border border-gray-200">
                  <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
                    <h2 class="text-base font-semibold text-gray-900">Reservations</h2>
                    <div class="text-xs text-gray-500">Placeholder</div>
                  </div>

                  <div class="overflow-x-auto">
                    <table class="min-w-full text-sm">
                      <thead class="bg-gray-50 text-gray-600">
                        <tr>
                          <th class="text-left font-medium px-5 py-3">Time</th>
                          <th class="text-left font-medium px-5 py-3">Guest</th>
                          <th class="text-right font-medium px-5 py-3">Size</th>
                          <th class="text-left font-medium px-5 py-3">Status</th>
                          <th class="text-right font-medium px-5 py-3">Action</th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr
                          v-for="r in reservations"
                          :key="r.id"
                          class="border-t border-gray-100"
                        >
                          <td class="px-5 py-3 font-medium text-gray-900">{{ r.time }}</td>
                          <td class="px-5 py-3 text-gray-700">
                            <div class="font-medium text-gray-900">{{ r.guest }}</div>
                            <div class="text-xs text-gray-500">{{ r.phone }}</div>
                          </td>
                          <td class="px-5 py-3 text-right text-gray-700">{{ r.size }} ppl</td>
                          <td class="px-5 py-3">
                            <span
                              class="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium"
                              :class="reservationStatusClass(r.status)"
                            >
                              {{ r.status }}
                            </span>
                          </td>
                          <td class="px-5 py-3 text-right">
                            <button type="button" class="text-indigo-700 hover:text-indigo-800 font-medium">
                              Check-in
                            </button>
                          </td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>

              <div class="bg-white rounded-2xl border border-gray-200">
                <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
                  <h2 class="text-base font-semibold text-gray-900">Billing Details</h2>
                  <div class="text-xs text-gray-500">Placeholder</div>
                </div>

                <div class="p-5">
                  <div v-if="!selectedCashierTable" class="text-center py-10">
                    <div class="text-sm font-semibold text-gray-900">No Table Selected</div>
                    <div class="mt-2 text-sm text-gray-500">
                      Select an occupied table to view bill and process payment.
                    </div>
                  </div>

                  <div v-else class="space-y-4">
                    <div class="rounded-xl border border-gray-200 p-4 bg-gray-50">
                      <div class="flex items-center justify-between">
                        <div class="text-sm font-semibold text-gray-900">{{ selectedCashierTable.id }}</div>
                        <span
                          class="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium bg-green-50 text-green-700 border border-green-200"
                        >
                          Occupied
                        </span>
                      </div>
                      <div class="mt-2 text-sm text-gray-600">Current bill (placeholder)</div>
                    </div>

                    <div class="rounded-xl border border-gray-200 p-4">
                      <ul class="space-y-2 text-sm">
                        <li
                          v-for="item in billItems"
                          :key="item.name"
                          class="flex items-center justify-between"
                        >
                          <span class="text-gray-700">{{ item.qty }}× {{ item.name }}</span>
                          <span class="font-medium text-gray-900">₹{{ item.total }}</span>
                        </li>
                      </ul>

                      <div class="mt-4 pt-3 border-t border-gray-100 space-y-2 text-sm">
                        <div class="flex items-center justify-between">
                          <span class="text-gray-600">Subtotal</span>
                          <span class="font-medium text-gray-900">₹{{ billSubtotal }}</span>
                        </div>
                        <div class="flex items-center justify-between">
                          <span class="text-gray-600">Tax</span>
                          <span class="font-medium text-gray-900">₹{{ billTax }}</span>
                        </div>
                        <div class="flex items-center justify-between text-base">
                          <span class="font-semibold text-gray-900">Total</span>
                          <span class="font-semibold text-gray-900">₹{{ billTotal }}</span>
                        </div>
                      </div>

                      <div class="mt-4 flex items-center justify-end gap-2">
                        <button
                          type="button"
                          class="px-3 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50"
                        >
                          Print
                        </button>
                        <button
                          type="button"
                          class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 transition"
                        >
                          Pay Now
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </section>
          </section>

          <!-- AI MENU RANKING (Manager) -->
          <section v-else-if="activeSectionId === 'ai'" class="space-y-6">
            <MenuRankingPanel />
          </section>

          <!-- SETTINGS -->
          <section v-else class="space-y-6">
            <AdminPlaceholderPanel
              title="Settings"
              description="Restaurant settings (tax, service charge, notification emails, etc.) will be implemented later."
            />
          </section>
        </main>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import AdminSidebar from '../../components/admin/AdminSidebar.vue'
import AdminTopbar from '../../components/admin/AdminTopbar.vue'
import SummaryCards from '../../components/admin/SummaryCards.vue'
import RecentOrdersTable from '../../components/admin/RecentOrdersTable.vue'
import AdminPlaceholderPanel from '../../components/admin/AdminPlaceholderPanel.vue'
import MenuRankingPanel from '../../components/ai/MenuRankingPanel.vue'

type DashboardRole = 'admin' | 'manager'

const props = withDefaults(
  defineProps<{
    role?: DashboardRole
  }>(),
  {
    role: 'admin'
  }
)

const isAdmin = computed(() => props.role === 'admin')
const isManager = computed(() => props.role === 'manager')

const sidebarRoleLabel = computed(() => (isAdmin.value ? 'Admin' : 'Manager'))

const topbarSubtitle = computed(() => {
  return isManager.value ? 'Manager • Fixed restaurant (frontend-only)' : 'Admin • All restaurants (frontend-only)'
})

type AdminSectionId =
  | 'dashboard'
  | 'restaurants'
  | 'revenue'
  | 'inventory'
  | 'menu'
  | 'staff'
  | 'tables'
  | 'kitchen'
  | 'cashier'
  | 'settings'
  | 'ai'

type AdminSection = {
  id: AdminSectionId
  label: string
}

const sections = computed<AdminSection[]>(() => {
  if (isManager.value) {
    return [
      { id: 'dashboard', label: 'Dashboard' },
      { id: 'revenue', label: 'Revenue' },
      { id: 'inventory', label: 'Inventory' },
      { id: 'menu', label: 'Menu' },
      { id: 'staff', label: 'Staff & Shifts' },
      { id: 'kitchen', label: 'Kitchen Display' },
      { id: 'cashier', label: 'Billing' },
      { id: 'ai', label: '✦ AI Menu Ranking' }
    ]
  }

  return [
    { id: 'dashboard', label: 'Dashboard' },
    { id: 'restaurants', label: 'Restaurants' },
    { id: 'revenue', label: 'Revenue' }
  ]
})

const activeSectionId = ref<AdminSectionId>('dashboard')

const activeSectionLabel = computed(() => {
  return sections.value.find((s) => s.id === activeSectionId.value)?.label ?? sidebarRoleLabel.value
})

function setActiveSection(sectionId: string) {
  const allowed = sections.value.some((s) => s.id === sectionId)
  if (!allowed) return
  activeSectionId.value = sectionId as AdminSectionId
}

const MOCK_BASE_URL = `${import.meta.env.BASE_URL}mock/`

async function loadMockJson<T>(fileName: string): Promise<T | null> {
  try {
    const response = await fetch(`${MOCK_BASE_URL}${fileName}`, {
      headers: {
        Accept: 'application/json'
      }
    })

    if (!response.ok) return null
    return (await response.json()) as T
  } catch {
    return null
  }
}

// Dashboard dummy data
const dashboardCards = computed(() => {
  if (isManager.value) {
    return [
      {
        label: 'Restaurant',
        value: selectedRestaurantName.value || 'Your Restaurant',
        helper: 'Fixed location (placeholder)'
      },
      { label: 'Revenue', value: '₹1,28,400', helper: 'Today (placeholder)' },
      { label: 'Low Stock Alerts', value: String(inventoryAlerts.value.length), helper: 'Needs attention' },
      { label: 'Open Orders', value: String(kitchenOrders.value.length), helper: 'In progress' }
    ]
  }

  return [
    { label: 'Total Restaurants', value: String(restaurants.value.length), helper: 'Active locations' },
    { label: 'Total Revenue', value: '₹18,42,350', helper: 'Last 30 days' },
    { label: 'Low Stock Alerts', value: String(inventoryAlerts.value.length), helper: 'Needs attention' },
    { label: 'Open Orders', value: String(kitchenOrders.value.length), helper: 'In progress' }
  ]
})

type RankingRow = {
  id: string
  rank: number
  name: string
  revenue: string
  orders: number
}

const restaurantRankingData = ref<RankingRow[] | null>(null)

const restaurantRanking = computed<RankingRow[]>(() => {
  return (
    restaurantRankingData.value ?? [
      { id: 'rest-001', rank: 1, name: 'RestroOps Downtown', revenue: '4,82,900', orders: 1204 },
      { id: 'rest-002', rank: 2, name: 'RestroOps City Mall', revenue: '3,96,420', orders: 987 },
      { id: 'rest-003', rank: 3, name: 'RestroOps Riverside', revenue: '3,21,880', orders: 812 },
      { id: 'rest-004', rank: 4, name: 'RestroOps Airport', revenue: '2,78,540', orders: 699 }
    ]
  )
})

// Orders
type OrderStatus = 'Pending' | 'Preparing' | 'Ready' | 'Completed'

type RecentOrder = {
  id: string
  customerName: string
  status: OrderStatus
  amount: string
}

const recentOrdersData = ref<RecentOrder[] | null>(null)

const recentOrders = computed<RecentOrder[]>(() => {
  return (
    recentOrdersData.value ?? [
      { id: 'A1024', customerName: 'Aditi Sharma', status: 'Pending', amount: '780' },
      { id: 'A1023', customerName: 'Rahul Mehta', status: 'Preparing', amount: '1,120' },
      { id: 'A1022', customerName: 'Sara Khan', status: 'Ready', amount: '560' },
      { id: 'A1021', customerName: 'Vikram Singh', status: 'Completed', amount: '2,040' }
    ]
  )
})

// Restaurants
type RestaurantStatus = 'Active' | 'Paused'

type RestaurantRow = {
  id: string
  name: string
  city: string
  status: RestaurantStatus
  revenue30d: string
  orders30d: number
}

const restaurantQuery = ref('')
const selectedRestaurantId = ref<string | null>(props.role === 'manager' ? 'rest-001' : null)

const restaurants = ref<RestaurantRow[]>([
  {
    id: 'rest-001',
    name: 'RestroOps Downtown',
    city: 'Bengaluru',
    status: 'Active',
    revenue30d: '4,82,900',
    orders30d: 1204
  },
  {
    id: 'rest-002',
    name: 'RestroOps City Mall',
    city: 'Hyderabad',
    status: 'Active',
    revenue30d: '3,96,420',
    orders30d: 987
  },
  {
    id: 'rest-003',
    name: 'RestroOps Riverside',
    city: 'Pune',
    status: 'Paused',
    revenue30d: '3,21,880',
    orders30d: 812
  },
  {
    id: 'rest-004',
    name: 'RestroOps Airport',
    city: 'Delhi',
    status: 'Active',
    revenue30d: '2,78,540',
    orders30d: 699
  }
])

const restaurantsFiltered = computed(() => {
  const q = restaurantQuery.value.trim().toLowerCase()
  if (!q) return restaurants.value
  return restaurants.value.filter((r) => {
    return (
      r.id.toLowerCase().includes(q) ||
      r.name.toLowerCase().includes(q) ||
      r.city.toLowerCase().includes(q)
    )
  })
})

const selectedRestaurantName = computed(() => {
  if (!selectedRestaurantId.value) return ''
  return restaurants.value.find((r) => r.id === selectedRestaurantId.value)?.name ??
    `Restaurant ${selectedRestaurantId.value}`
})

const selectedRestaurantCards = computed(() => [
  { label: 'Revenue (30d)', value: '₹4,82,900', helper: 'Placeholder' },
  { label: 'Orders (30d)', value: '1,204', helper: 'Placeholder' },
  { label: 'Avg Ticket', value: '₹615', helper: 'Placeholder' },
  { label: 'Low Stock', value: '7', helper: 'Items needing reorder' }
])

function openRestaurant(id: string) {
  selectedRestaurantId.value = id
}

function goToRevenue() {
  activeSectionId.value = 'revenue'
}

function restaurantStatusClass(status: RestaurantStatus): string {
  switch (status) {
    case 'Active':
      return 'bg-green-50 text-green-700 border border-green-200'
    case 'Paused':
      return 'bg-gray-50 text-gray-700 border border-gray-200'
    default:
      return 'bg-gray-50 text-gray-700 border border-gray-200'
  }
}

// Revenue
type Period = '7d' | '30d' | '90d'

type ReportRow = {
  date: string
  orders: number
  gross: string
  tax: string
  net: string
}

const revenuePeriod = ref<Period>('30d')

const revenueSubtitle = computed(() => {
  void revenuePeriod.value
  if (selectedRestaurantId.value) {
    return `Showing report for ${selectedRestaurantName.value || selectedRestaurantId.value} (placeholder)`
  }

  return isManager.value
    ? 'Showing report for your restaurant (placeholder)'
    : 'Showing report for all restaurants (placeholder)'
})

const revenueReportRowsData = ref<ReportRow[] | null>(null)

const revenueReportRows = computed<ReportRow[]>(() => {
  void revenuePeriod.value
  return (
    revenueReportRowsData.value ?? [
      { date: '2026-03-09', orders: 214, gross: '1,28,400', tax: '6,420', net: '1,21,980' },
      { date: '2026-03-08', orders: 198, gross: '1,16,920', tax: '5,846', net: '1,11,074' },
      { date: '2026-03-07', orders: 172, gross: '1,02,640', tax: '5,132', net: '97,508' },
      { date: '2026-03-06', orders: 189, gross: '1,10,530', tax: '5,526', net: '1,05,004' }
    ]
  )
})

// Inventory
type InventoryStatus = 'In Stock' | 'Low Stock' | 'Critical'

type InventoryItem = {
  id: string
  name: string
  stock: string
  status: InventoryStatus
  reorderLevel: string
  supplier: string
}

const inventoryQuery = ref('')

const inventoryItemsData = ref<InventoryItem[] | null>(null)

const inventoryItems = computed<InventoryItem[]>(() => {
  return (
    inventoryItemsData.value ?? [
      {
        id: 'inv-001',
        name: 'Tomatoes (Roma)',
        stock: '12 kg',
        status: 'In Stock',
        reorderLevel: '5 kg',
        supplier: 'FreshFarms'
      },
      {
        id: 'inv-002',
        name: 'Mozzarella Cheese',
        stock: '2.5 kg',
        status: 'Low Stock',
        reorderLevel: '5 kg',
        supplier: 'DairyBest'
      },
      {
        id: 'inv-003',
        name: '00 Flour',
        stock: '45 kg',
        status: 'In Stock',
        reorderLevel: '20 kg',
        supplier: 'GrainCo'
      },
      {
        id: 'inv-004',
        name: 'Basil Leaves',
        stock: '0.2 kg',
        status: 'Critical',
        reorderLevel: '0.5 kg',
        supplier: 'FreshFarms'
      },
      {
        id: 'inv-005',
        name: 'Olive Oil (EV)',
        stock: '8 L',
        status: 'In Stock',
        reorderLevel: '5 L',
        supplier: 'OilMasters'
      }
    ]
  )
})

const inventoryFiltered = computed(() => {
  const q = inventoryQuery.value.trim().toLowerCase()
  if (!q) return inventoryItems.value
  return inventoryItems.value.filter((i) => i.name.toLowerCase().includes(q))
})

type AlertLevel = 'Low' | 'Critical'

type AlertItem = {
  id: string
  title: string
  detail: string
  level: AlertLevel
}

const inventoryAlertsData = ref<AlertItem[] | null>(null)

const inventoryAlerts = computed<AlertItem[]>(() => {
  return (
    inventoryAlertsData.value ?? [
      {
        id: 'a-001',
        title: 'Mozzarella Cheese is low',
        detail: 'Current stock: 2.5 kg • Reorder level: 5 kg',
        level: 'Low'
      },
      {
        id: 'a-002',
        title: 'Basil Leaves is critical',
        detail: 'Current stock: 0.2 kg • Reorder level: 0.5 kg',
        level: 'Critical'
      }
    ]
  )
})

const inventoryCards = computed(() => {
  const total = inventoryItems.value.length
  const low = inventoryItems.value.filter((i) => i.status === 'Low Stock').length
  const critical = inventoryItems.value.filter((i) => i.status === 'Critical').length
  return [
    { label: 'Total Items', value: String(total), helper: 'Tracked in inventory' },
    { label: 'Low Stock', value: String(low), helper: 'Needs reorder soon' },
    { label: 'Critical', value: String(critical), helper: 'Urgent' },
    { label: 'Suppliers', value: '6', helper: 'Active' }
  ]
})

const isInventoryModalOpen = ref(false)

const inventoryDraft = reactive<InventoryItem>(newInventoryDraft())

function newInventoryDraft(): InventoryItem {
  return {
    id: '',
    name: '',
    stock: '',
    status: 'In Stock',
    reorderLevel: '',
    supplier: ''
  }
}

function ensureInventoryItems(): InventoryItem[] {
  if (!inventoryItemsData.value) {
    inventoryItemsData.value = inventoryItems.value.map((item) => ({ ...item }))
  }
  return inventoryItemsData.value
}

function openNewInventoryItem() {
  Object.assign(inventoryDraft, newInventoryDraft())
  isInventoryModalOpen.value = true
}

function openEditInventoryItem(id: string) {
  const target = inventoryItems.value.find((item) => item.id === id)
  if (!target) return

  Object.assign(inventoryDraft, { ...target })
  isInventoryModalOpen.value = true
}

function closeInventoryModal() {
  isInventoryModalOpen.value = false
}

function saveInventoryItem() {
  if (!inventoryDraft.name.trim()) return

  const store = ensureInventoryItems()

  const payload: InventoryItem = {
    id: inventoryDraft.id || `inv-${Date.now()}`,
    name: inventoryDraft.name.trim(),
    stock: inventoryDraft.stock.trim(),
    status: inventoryDraft.status,
    reorderLevel: inventoryDraft.reorderLevel.trim(),
    supplier: inventoryDraft.supplier.trim()
  }

  const idx = store.findIndex((item) => item.id === payload.id)
  if (idx >= 0) store[idx] = payload
  else store.unshift(payload)

  isInventoryModalOpen.value = false
}

function deleteInventoryItem(id: string) {
  const store = ensureInventoryItems()
  inventoryItemsData.value = store.filter((item) => item.id !== id)
}

function stockStatusClass(status: InventoryStatus): string {
  switch (status) {
    case 'In Stock':
      return 'bg-green-50 text-green-700 border border-green-200'
    case 'Low Stock':
      return 'bg-yellow-50 text-yellow-700 border border-yellow-200'
    case 'Critical':
      return 'bg-red-50 text-red-700 border border-red-200'
    default:
      return 'bg-gray-50 text-gray-700 border border-gray-200'
  }
}

function alertClass(level: AlertLevel): string {
  switch (level) {
    case 'Low':
      return 'bg-yellow-50 text-yellow-700 border border-yellow-200'
    case 'Critical':
      return 'bg-red-50 text-red-700 border border-red-200'
    default:
      return 'bg-gray-50 text-gray-700 border border-gray-200'
  }
}

// Menu management
type VegFilter = 'all' | 'veg' | 'nonveg'

type Category = {
  id: string
  name: string
}

type Ingredient = {
  name: string
  quantity: string
}

type Dish = {
  id: string
  name: string
  categoryId: string
  isVeg: boolean
  cost: number
  price: number
  ingredients: Ingredient[]
}

const categories = ref<Category[]>([
  { id: 'starters', name: 'Starters' },
  { id: 'main', name: 'Main Course' },
  { id: 'tandoori', name: 'Tandoori' },
  { id: 'bread', name: 'Bread/Roti' },
  { id: 'mocktails', name: 'Mock tails' },
  { id: 'desserts', name: 'Deserts' }
])

const dishes = ref<Dish[]>([
  {
    id: 'dish-001',
    name: 'Paneer Tikka',
    categoryId: 'starters',
    isVeg: true,
    cost: 140,
    price: 289,
    ingredients: [
      { name: 'Paneer', quantity: '200 g' },
      { name: 'Spices', quantity: '15 g' }
    ]
  },
  {
    id: 'dish-002',
    name: 'Chicken Tandoori',
    categoryId: 'tandoori',
    isVeg: false,
    cost: 220,
    price: 399,
    ingredients: [{ name: 'Chicken', quantity: '250 g' }]
  },
  {
    id: 'dish-003',
    name: 'Veg Biryani',
    categoryId: 'main',
    isVeg: true,
    cost: 180,
    price: 319,
    ingredients: [{ name: 'Rice', quantity: '180 g' }]
  }
])

const selectedCategoryId = ref<string>(categories.value[0]?.id ?? 'starters')
const vegFilter = ref<VegFilter>('all')
const menuQuery = ref('')

const selectedCategoryName = computed(() => {
  return categories.value.find((c) => c.id === selectedCategoryId.value)?.name ?? 'Menu'
})

const filteredDishes = computed(() => {
  const q = menuQuery.value.trim().toLowerCase()

  return dishes.value
    .filter((d) => d.categoryId === selectedCategoryId.value)
    .filter((d) => {
      if (vegFilter.value === 'all') return true
      if (vegFilter.value === 'veg') return d.isVeg
      return !d.isVeg
    })
    .filter((d) => (q ? d.name.toLowerCase().includes(q) : true))
})

function dishCount(categoryId: string) {
  return dishes.value.filter((d) => d.categoryId === categoryId).length
}

function addCategory() {
  const next = categories.value.length + 1
  categories.value.push({ id: `cat-${next}`, name: `New Category ${next}` })
}

function renameCategory(categoryId: string) {
  const cat = categories.value.find((c) => c.id === categoryId)
  if (!cat) return
  cat.name = `${cat.name} (Renamed)`
}

function deleteCategory(categoryId: string) {
  if (categories.value.length <= 1) return
  const idx = categories.value.findIndex((c) => c.id === categoryId)
  if (idx < 0) return

  const removed = categories.value[idx]
  if (!removed) return
  categories.value.splice(idx, 1)

  dishes.value = dishes.value.filter((d) => d.categoryId !== removed.id)

  if (selectedCategoryId.value === categoryId) {
    selectedCategoryId.value = categories.value[0]?.id ?? 'starters'
  }
}

const isDishModalOpen = ref(false)

const dishDraft = reactive<{
  id: string
  name: string
  categoryId: string
  isVeg: boolean
  cost: number
  price: number
  ingredients: Ingredient[]
}>(newDishDraft())

function newDishDraft() {
  return {
    id: '',
    name: '',
    categoryId: selectedCategoryId.value,
    isVeg: true,
    cost: 0,
    price: 0,
    ingredients: []
  }
}

const dishMarginLabel = computed(() => {
  const price = Number(dishDraft.price) || 0
  const cost = Number(dishDraft.cost) || 0
  const profit = price - cost
  if (price <= 0) return `₹${profit} • 0%`
  const margin = Math.round((profit / price) * 100)
  return `₹${profit} • ${margin}%`
})

function openNewDish() {
  Object.assign(dishDraft, newDishDraft())
  isDishModalOpen.value = true
}

function openEditDish(dishId: string) {
  const dish = dishes.value.find((d) => d.id === dishId)
  if (!dish) return

  Object.assign(dishDraft, {
    id: dish.id,
    name: dish.name,
    categoryId: dish.categoryId,
    isVeg: dish.isVeg,
    cost: dish.cost,
    price: dish.price,
    ingredients: dish.ingredients.map((i) => ({ ...i }))
  })

  isDishModalOpen.value = true
}

function closeDishModal() {
  isDishModalOpen.value = false
}

function addDishIngredient() {
  dishDraft.ingredients.push({ name: '', quantity: '' })
}

function removeDishIngredient(index: number) {
  dishDraft.ingredients.splice(index, 1)
}

function saveDish() {
  if (!dishDraft.name.trim()) return

  const payload: Dish = {
    id: dishDraft.id || `dish-${String(Date.now())}`,
    name: dishDraft.name.trim(),
    categoryId: selectedCategoryId.value,
    isVeg: Boolean(dishDraft.isVeg),
    cost: Number(dishDraft.cost) || 0,
    price: Number(dishDraft.price) || 0,
    ingredients: dishDraft.ingredients.map((i) => ({ ...i }))
  }

  const idx = dishes.value.findIndex((d) => d.id === payload.id)
  if (idx >= 0) dishes.value[idx] = payload
  else dishes.value.push(payload)

  isDishModalOpen.value = false
}

// Staff & shifts
type StaffStatus = 'Online' | 'Offline' | 'On Leave'

type StaffRole = 'Manager' | 'Waitstaff' | 'Kitchen' | 'Cashier'

type StaffMember = {
  id: string
  name: string
  role: StaffRole
  status: StaffStatus
  email: string
}

type ShiftType = 'Morning' | 'Evening' | 'Full Day'

type Shift = {
  id: string
  date: string
  time: string
  assigned: string
  type: ShiftType
}

const staffData = ref<StaffMember[] | null>(null)

const staff = computed<StaffMember[]>(() => {
  return (
    staffData.value ?? [
      {
        id: 's-001',
        name: 'Aditi Sharma',
        role: 'Waitstaff',
        status: 'Online',
        email: 'aditi@restroops.com'
      },
      {
        id: 's-002',
        name: 'Rahul Mehta',
        role: 'Kitchen',
        status: 'Offline',
        email: 'rahul@restroops.com'
      },
      {
        id: 's-003',
        name: 'Sara Khan',
        role: 'Cashier',
        status: 'Online',
        email: 'sara@restroops.com'
      },
      {
        id: 's-004',
        name: 'Vikram Singh',
        role: 'Manager',
        status: 'On Leave',
        email: 'vikram@restroops.com'
      }
    ]
  )
})

const shiftsData = ref<Shift[] | null>(null)

const shifts = computed<Shift[]>(() => {
  return (
    shiftsData.value ?? [
      {
        id: 'sh-001',
        date: '2026-03-09',
        time: '10:00 - 18:00',
        assigned: 'Aditi Sharma',
        type: 'Morning'
      },
      {
        id: 'sh-002',
        date: '2026-03-09',
        time: '12:00 - 20:00',
        assigned: 'Rahul Mehta',
        type: 'Full Day'
      },
      {
        id: 'sh-003',
        date: '2026-03-09',
        time: '16:00 - 23:00',
        assigned: 'Sara Khan',
        type: 'Evening'
      }
    ]
  )
})

const staffCards = computed(() => {
  const total = staff.value.length
  const online = staff.value.filter((s) => s.status === 'Online').length
  const shiftsToday = shifts.value.length
  return [
    { label: 'Total Staff', value: String(total), helper: 'On roster' },
    { label: 'Online Now', value: String(online), helper: 'Live status' },
    { label: 'Shifts Today', value: String(shiftsToday), helper: 'Scheduled' },
    { label: 'Open Roles', value: '2', helper: 'Hiring pipeline' }
  ]
})

const isStaffModalOpen = ref(false)

const staffDraft = reactive<StaffMember>(newStaffDraft())

function newStaffDraft(): StaffMember {
  return {
    id: '',
    name: '',
    role: 'Waitstaff',
    status: 'Offline',
    email: ''
  }
}

function ensureStaffData(): StaffMember[] {
  if (!staffData.value) {
    staffData.value = staff.value.map((member) => ({ ...member }))
  }
  return staffData.value
}

function openNewStaff() {
  Object.assign(staffDraft, newStaffDraft())
  isStaffModalOpen.value = true
}

function openEditStaff(id: string) {
  const target = staff.value.find((member) => member.id === id)
  if (!target) return

  Object.assign(staffDraft, { ...target })
  isStaffModalOpen.value = true
}

function closeStaffModal() {
  isStaffModalOpen.value = false
}

function saveStaff() {
  if (!staffDraft.name.trim() || !staffDraft.email.trim()) return

  const store = ensureStaffData()

  const payload: StaffMember = {
    id: staffDraft.id || `s-${Date.now()}`,
    name: staffDraft.name.trim(),
    role: staffDraft.role,
    status: staffDraft.status,
    email: staffDraft.email.trim()
  }

  const idx = store.findIndex((member) => member.id === payload.id)
  if (idx >= 0) store[idx] = payload
  else store.unshift(payload)

  isStaffModalOpen.value = false
}

function deleteStaff(id: string) {
  const store = ensureStaffData()
  staffData.value = store.filter((member) => member.id !== id)
}

const isShiftModalOpen = ref(false)

const shiftDraft = reactive<Shift>(newShiftDraft())

function newShiftDraft(): Shift {
  return {
    id: '',
    date: '',
    time: '',
    assigned: '',
    type: 'Morning'
  }
}

function ensureShiftsData(): Shift[] {
  if (!shiftsData.value) {
    shiftsData.value = shifts.value.map((shift) => ({ ...shift }))
  }
  return shiftsData.value
}

function openNewShift() {
  Object.assign(shiftDraft, newShiftDraft())
  isShiftModalOpen.value = true
}

function openEditShift(id: string) {
  const target = shifts.value.find((shift) => shift.id === id)
  if (!target) return

  Object.assign(shiftDraft, { ...target })
  isShiftModalOpen.value = true
}

function closeShiftModal() {
  isShiftModalOpen.value = false
}

function saveShift() {
  if (!shiftDraft.date.trim() || !shiftDraft.time.trim() || !shiftDraft.assigned.trim()) return

  const store = ensureShiftsData()

  const payload: Shift = {
    id: shiftDraft.id || `sh-${Date.now()}`,
    date: shiftDraft.date.trim(),
    time: shiftDraft.time.trim(),
    assigned: shiftDraft.assigned.trim(),
    type: shiftDraft.type
  }

  const idx = store.findIndex((shift) => shift.id === payload.id)
  if (idx >= 0) store[idx] = payload
  else store.unshift(payload)

  isShiftModalOpen.value = false
}

function deleteShift(id: string) {
  const store = ensureShiftsData()
  shiftsData.value = store.filter((shift) => shift.id !== id)
}

function staffStatusClass(status: StaffStatus): string {
  switch (status) {
    case 'Online':
      return 'bg-green-50 text-green-700 border border-green-200'
    case 'Offline':
      return 'bg-gray-50 text-gray-700 border border-gray-200'
    case 'On Leave':
      return 'bg-yellow-50 text-yellow-700 border border-yellow-200'
    default:
      return 'bg-gray-50 text-gray-700 border border-gray-200'
  }
}

// Tables & orders
type TableStatus = 'Empty' | 'Occupied' | 'Reserved'

type Table = {
  id: string
  seats: number
  status: TableStatus
  guests?: number
}

type OrderItem = {
  name: string
  qty: number
  total: string
}

const tablesData = ref<Table[] | null>(null)

const tables = computed<Table[]>(() => {
  return (
    tablesData.value ?? [
      { id: 'T1', seats: 4, status: 'Empty', guests: 0 },
      { id: 'T2', seats: 4, status: 'Empty', guests: 0 },
      { id: 'T3', seats: 4, status: 'Occupied', guests: 2 },
      { id: 'T4', seats: 2, status: 'Empty', guests: 0 },
      { id: 'T5', seats: 6, status: 'Occupied', guests: 4 },
      { id: 'T6', seats: 4, status: 'Reserved', guests: 0 },
      { id: 'T7', seats: 2, status: 'Empty', guests: 0 },
      { id: 'T8', seats: 4, status: 'Empty', guests: 0 },
      { id: 'T9', seats: 6, status: 'Reserved', guests: 0 },
      { id: 'T10', seats: 2, status: 'Empty', guests: 0 },
      { id: 'T11', seats: 4, status: 'Empty', guests: 0 },
      { id: 'T12', seats: 4, status: 'Empty', guests: 0 }
    ]
  )
})

const selectedTableId = ref<string | null>(null)

const selectedTable = computed(() => {
  return tables.value.find((t) => t.id === selectedTableId.value) ?? null
})

const orderItems = computed<OrderItem[]>(() => {
  if (!selectedTable.value) return []
  if (selectedTable.value.status === 'Empty') return []

  return [
    { name: 'Margherita Pizza', qty: 1, total: '399' },
    { name: 'Classic Cold Coffee', qty: 2, total: '298' }
  ]
})

const orderTotal = computed(() => {
  const sum = orderItems.value.reduce((acc, item) => {
    return acc + Number(item.total.replace(/,/g, ''))
  }, 0)

  return sum.toLocaleString('en-IN')
})

function selectTable(id: string) {
  selectedTableId.value = id
}

function clearSelection() {
  selectedTableId.value = null
}

function tableStatusClass(status: TableStatus): string {
  switch (status) {
    case 'Empty':
      return 'bg-gray-50 text-gray-700 border border-gray-200'
    case 'Occupied':
      return 'bg-green-50 text-green-700 border border-green-200'
    case 'Reserved':
      return 'bg-yellow-50 text-yellow-700 border border-yellow-200'
    default:
      return 'bg-gray-50 text-gray-700 border border-gray-200'
  }
}

function tableCardClass(table: Table): string {
  const isSelected = selectedTableId.value === table.id
  if (isSelected) return 'border-indigo-300 ring-2 ring-indigo-100 bg-indigo-50/40'
  return 'border-gray-200 hover:bg-gray-50'
}

// Kitchen display
type KitchenStatus = 'Cooking' | 'Ready'

type KitchenOrderItem = {
  name: string
  qty: number
  note?: string
}

type KitchenOrder = {
  id: string
  table: number
  age: string
  status: KitchenStatus
  items: KitchenOrderItem[]
}

const kitchenOrdersData = ref<KitchenOrder[] | null>(null)

const kitchenOrders = computed<KitchenOrder[]>(() => {
  return (
    kitchenOrdersData.value ?? [
      {
        id: '101',
        table: 3,
        age: '17 minutes ago',
        status: 'Cooking',
        items: [
          { qty: 1, name: 'Truffle Mushroom Risotto', note: 'No parsley' },
          { qty: 2, name: 'Craft IPA' }
        ]
      },
      {
        id: '102',
        table: 5,
        age: '27 minutes ago',
        status: 'Ready',
        items: [{ qty: 2, name: 'Wagyu Burger' }]
      }
    ]
  )
})

function kitchenStatusClass(status: KitchenStatus): string {
  switch (status) {
    case 'Cooking':
      return 'bg-blue-50 text-blue-700 border border-blue-200'
    case 'Ready':
      return 'bg-green-50 text-green-700 border border-green-200'
    default:
      return 'bg-gray-50 text-gray-700 border border-gray-200'
  }
}

// Cashier & billing
type CashierTable = {
  id: string
  status: 'Occupied' | 'Empty'
}

type ReservationStatus = 'confirmed' | 'pending'

type Reservation = {
  id: string
  time: string
  guest: string
  phone: string
  size: number
  status: ReservationStatus
}

type BillItem = {
  name: string
  qty: number
  total: string
}

const cashierTablesData = ref<CashierTable[] | null>(null)

const cashierTables = computed<CashierTable[]>(() => {
  return (
    cashierTablesData.value ?? [
      { id: 'T1', status: 'Empty' },
      { id: 'T2', status: 'Empty' },
      { id: 'T3', status: 'Occupied' },
      { id: 'T4', status: 'Empty' },
      { id: 'T5', status: 'Occupied' },
      { id: 'T6', status: 'Empty' },
      { id: 'T7', status: 'Empty' },
      { id: 'T8', status: 'Empty' },
      { id: 'T9', status: 'Empty' },
      { id: 'T10', status: 'Empty' },
      { id: 'T11', status: 'Empty' },
      { id: 'T12', status: 'Empty' }
    ]
  )
})

const selectedCashierTableId = ref<string | null>(null)

const selectedCashierTable = computed(() => {
  return cashierTables.value.find((t) => t.id === selectedCashierTableId.value && t.status === 'Occupied') ?? null
})

const reservationsData = ref<Reservation[] | null>(null)

const reservations = computed<Reservation[]>(() => {
  return (
    reservationsData.value ?? [
      {
        id: 'res-001',
        time: '19:00',
        guest: 'John Doe',
        phone: '555-0123',
        size: 4,
        status: 'confirmed'
      },
      {
        id: 'res-002',
        time: '20:30',
        guest: 'Jane Smith',
        phone: '555-0188',
        size: 2,
        status: 'pending'
      }
    ]
  )
})

onMounted(async () => {
  const [
    restaurantsJson,
    rankingJson,
    recentOrdersJson,
    revenueReportJson,
    inventoryJson,
    inventoryAlertsJson,
    menuJson,
    staffJson,
    shiftsJson,
    tablesJson,
    kitchenOrdersJson,
    cashierTablesJson,
    reservationsJson
  ] = await Promise.all([
    loadMockJson<RestaurantRow[]>('restaurants.json'),
    loadMockJson<RankingRow[]>('restaurantRanking.json'),
    loadMockJson<RecentOrder[]>('recentOrders.json'),
    loadMockJson<ReportRow[]>('revenueReport.json'),
    loadMockJson<InventoryItem[]>('inventory.json'),
    loadMockJson<AlertItem[]>('inventoryAlerts.json'),
    loadMockJson<{ categories?: Category[]; dishes?: Dish[] }>('menu.json'),
    loadMockJson<StaffMember[]>('staff.json'),
    loadMockJson<Shift[]>('shifts.json'),
    loadMockJson<Table[]>('tables.json'),
    loadMockJson<KitchenOrder[]>('kitchenOrders.json'),
    loadMockJson<CashierTable[]>('cashierTables.json'),
    loadMockJson<Reservation[]>('reservations.json')
  ])

  if (restaurantsJson) restaurants.value = restaurantsJson

  if (props.role === 'manager') {
    const firstRestaurantId = restaurants.value[0]?.id
    if (firstRestaurantId) selectedRestaurantId.value = firstRestaurantId
  }

  if (rankingJson) restaurantRankingData.value = rankingJson
  if (recentOrdersJson) recentOrdersData.value = recentOrdersJson
  if (revenueReportJson) revenueReportRowsData.value = revenueReportJson
  if (inventoryJson) inventoryItemsData.value = inventoryJson
  if (inventoryAlertsJson) inventoryAlertsData.value = inventoryAlertsJson

  if (menuJson?.categories) categories.value = menuJson.categories
  if (menuJson?.dishes) dishes.value = menuJson.dishes

  if (categories.value.length > 0 && !categories.value.some((c) => c.id === selectedCategoryId.value)) {
    const firstCategoryId = categories.value[0]?.id
    if (firstCategoryId) selectedCategoryId.value = firstCategoryId
  }

  if (staffJson) staffData.value = staffJson
  if (shiftsJson) shiftsData.value = shiftsJson
  if (tablesJson) tablesData.value = tablesJson
  if (kitchenOrdersJson) kitchenOrdersData.value = kitchenOrdersJson
  if (cashierTablesJson) cashierTablesData.value = cashierTablesJson
  if (reservationsJson) reservationsData.value = reservationsJson
})

const billItems = computed<BillItem[]>(() => {
  if (!selectedCashierTable.value) return []
  return [
    { name: 'Veg Biryani', qty: 1, total: '319' },
    { name: 'Paneer Tikka', qty: 1, total: '289' },
    { name: 'Cold Coffee', qty: 2, total: '298' }
  ]
})

const billSubtotal = computed(() => {
  const sum = billItems.value.reduce((acc, item) => acc + Number(item.total.replace(/,/g, '')), 0)
  return sum.toLocaleString('en-IN')
})

const billTax = computed(() => {
  if (!selectedCashierTable.value) return '0'
  const base = Number(billSubtotal.value.replace(/,/g, ''))
  return Math.round(base * 0.05).toLocaleString('en-IN')
})

const billTotal = computed(() => {
  const base = Number(billSubtotal.value.replace(/,/g, ''))
  const t = Number(billTax.value.replace(/,/g, ''))
  return (base + t).toLocaleString('en-IN')
})

function selectCashierTable(id: string) {
  selectedCashierTableId.value = id
}

function tableTileClass(table: CashierTable): string {
  const isSelected = selectedCashierTableId.value === table.id
  if (table.status === 'Occupied') {
    return isSelected
      ? 'border-green-300 ring-2 ring-green-100 bg-green-50'
      : 'border-green-200 bg-green-50/50 hover:bg-green-50'
  }

  return isSelected ? 'border-gray-300 ring-2 ring-gray-100 bg-gray-50' : 'border-gray-200 hover:bg-gray-50'
}

function reservationStatusClass(status: ReservationStatus): string {
  switch (status) {
    case 'confirmed':
      return 'bg-green-50 text-green-700 border border-green-200'
    case 'pending':
      return 'bg-yellow-50 text-yellow-700 border border-yellow-200'
    default:
      return 'bg-gray-50 text-gray-700 border border-gray-200'
  }
}
</script>
