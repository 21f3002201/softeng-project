<template>
  <div class="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-purple-50 text-gray-800 flex">
    <AdminSidebar
      :sections="sections"
      :active-section-id="activeSectionId"
      role-label="Manager"
      @select="activeSectionId = $event"
    />

    <div class="flex-1 min-w-0">
      <AdminTopbar title="Manager Dashboard" :subtitle="`Manager · Restaurant ${restaurantId}`" />

      <main class="px-6 py-6 max-w-7xl mx-auto space-y-6">

        <!-- ── DASHBOARD ─────────────────────────────────────── -->
        <section v-if="activeSectionId === 'dashboard'" class="space-y-6">
          <SummaryCards :cards="summaryCards" />

          <!-- Row 1: Daily Revenue line + Order Status doughnut -->
          <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div class="lg:col-span-2 bg-white rounded-2xl border border-gray-200 p-5">
              <div class="flex items-center justify-between mb-4">
                <h2 class="text-base font-semibold text-gray-900">Daily Revenue & Orders</h2>
                <span class="text-xs text-gray-400">Last 30 days</span>
              </div>
              <div v-if="dashLoading" class="h-64 flex items-center justify-center text-gray-400">Loading…</div>
              <div v-else-if="!dashStats?.daily?.length" class="h-64 flex items-center justify-center text-gray-400">No data yet</div>
              <div v-else class="relative h-64 w-full"><canvas ref="lineChartRef"></canvas></div>
            </div>

            <div class="bg-white rounded-2xl border border-gray-200 p-5">
              <h2 class="text-base font-semibold text-gray-900 mb-4">Order Status</h2>
              <div v-if="dashLoading" class="h-64 flex items-center justify-center text-gray-400">Loading…</div>
              <div v-else-if="!dashStats?.status_breakdown?.length" class="h-64 flex items-center justify-center text-gray-400">No orders yet</div>
              <div v-else class="relative h-64 w-full flex items-center justify-center"><canvas ref="statusChartRef"></canvas></div>
            </div>
          </div>

          <!-- Row 2: Top selling items bar chart -->
          <div class="bg-white rounded-2xl border border-gray-200 p-5">
            <div class="flex items-center justify-between mb-4">
              <h2 class="text-base font-semibold text-gray-900">Top Selling Items</h2>
              <span class="text-xs text-gray-400">Last 30 days · by quantity</span>
            </div>
            <div v-if="dashLoading" class="h-64 flex items-center justify-center text-gray-400">Loading…</div>
            <div v-else-if="!dashStats?.top_items?.length" class="h-64 flex items-center justify-center text-gray-400">No sales data yet</div>
            <div v-else class="relative h-64 w-full"><canvas ref="topItemsChartRef"></canvas></div>
          </div>
        </section>

        <!-- ── MENU CRUD ──────────────────────────────────────── -->
        <section v-else-if="activeSectionId === 'menu'" class="space-y-6">

          <!-- Toolbar -->
          <div class="bg-white rounded-2xl border border-gray-200">
            <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 px-5 py-4 border-b border-gray-200">
              <div>
                <h2 class="text-base font-semibold text-gray-900">Menu Items</h2>
                <p class="text-sm text-gray-500">{{ filteredItems.length }} item(s) · manage your menu</p>
              </div>
              <div class="flex flex-wrap items-center gap-2">
                <!-- Veg filter -->
                <div class="inline-flex rounded-lg border border-gray-300 overflow-hidden">
                  <button v-for="f in vegFilters" :key="f.value" type="button"
                    class="px-3 py-2 text-sm"
                    :class="vegFilter === f.value ? 'bg-indigo-50 text-indigo-700' : 'bg-white text-gray-700 hover:bg-gray-50'"
                    @click="vegFilter = f.value">{{ f.label }}
                  </button>
                </div>
                <!-- Availability filter -->
                <label class="flex items-center gap-2 text-sm text-gray-700 cursor-pointer">
                  <input v-model="showUnavailable" type="checkbox" class="rounded" />
                  Show unavailable
                </label>
                <input
                  v-model="menuQuery"
                  type="search"
                  placeholder="Search dishes…"
                  class="w-52 px-3 py-2 rounded-lg border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                />
                <button
                  @click="openNewItem"
                  class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 transition"
                >
                  + Add Dish
                </button>
              </div>
            </div>

            <!-- Loading -->
            <div v-if="menuLoading" class="p-10 text-center text-gray-400">Loading menu…</div>

            <!-- Grid of dish cards -->
            <div v-else class="p-5">
              <div class="grid gap-4 [grid-template-columns:repeat(auto-fill,minmax(220px,1fr))]">

                <div
                  v-for="item in filteredItems"
                  :key="item.id"
                  class="rounded-2xl border border-gray-200 bg-white overflow-hidden transition hover:border-indigo-200 hover:shadow-sm"
                  :class="!item.is_available ? 'opacity-60' : ''"
                >
                  <!-- Image -->
                  <div class="h-32 bg-gray-100 flex items-center justify-center overflow-hidden">
                    <img
                      v-if="item.image_base64"
                      :src="item.image_base64.startsWith('data:') ? item.image_base64 : `data:image/jpeg;base64,${item.image_base64}`"
                      class="w-full h-full object-cover"
                      alt=""
                    />
                    <span v-else class="text-xs text-gray-400">No image</span>
                  </div>

                  <div class="p-4 space-y-2">
                    <div class="flex items-start justify-between gap-2">
                      <span class="text-sm font-semibold text-gray-900 leading-snug">{{ item.name }}</span>
                      <span class="shrink-0 inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium"
                        :class="item.is_available
                          ? 'bg-green-50 text-green-700 border border-green-200'
                          : 'bg-gray-100 text-gray-500 border border-gray-200'">
                        {{ item.is_available ? 'Available' : 'Unavailable' }}
                      </span>
                    </div>
                    <p v-if="item.description" class="text-xs text-gray-500 line-clamp-2">{{ item.description }}</p>
                    <div class="text-sm font-semibold text-gray-900">₹{{ item.price.toFixed(2) }}</div>

                    <div class="pt-2 flex items-center gap-2">
                      <button
                        @click="openEditItem(item)"
                        class="flex-1 px-3 py-1.5 rounded-lg border border-gray-300 text-xs text-gray-700 hover:bg-gray-50 transition"
                      >Edit</button>
                      <button
                        @click="toggleAvailability(item)"
                        class="flex-1 px-3 py-1.5 rounded-lg border text-xs transition"
                        :class="item.is_available
                          ? 'border-yellow-200 text-yellow-700 hover:bg-yellow-50'
                          : 'border-green-200 text-green-700 hover:bg-green-50'"
                      >{{ item.is_available ? 'Disable' : 'Enable' }}</button>
                    </div>
                  </div>
                </div>

                <!-- Add new placeholder card -->
                <button
                  type="button"
                  class="rounded-2xl border-2 border-dashed border-gray-300 bg-white p-4 flex flex-col items-center justify-center min-h-[200px] text-gray-700 hover:bg-gray-50 hover:border-indigo-300 transition"
                  @click="openNewItem"
                >
                  <div class="text-3xl leading-none text-indigo-700">+</div>
                  <div class="mt-2 text-sm font-semibold text-gray-900">Add Dish</div>
                </button>

              </div>
              <p v-if="filteredItems.length === 0 && !menuLoading" class="text-center text-gray-400 py-10">No items found.</p>
            </div>
          </div>
        </section>

        <!-- ── INVENTORY ──────────────────────────────────────── -->
        <section v-else-if="activeSectionId === 'inventory'" class="space-y-6">
          <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div class="bg-white rounded-2xl border border-gray-200 p-4">
              <p class="text-xs text-gray-500">Total Items</p>
              <p class="text-2xl font-semibold text-gray-900 mt-1">{{ inventoryItems.length }}</p>
            </div>
            <div class="bg-white rounded-2xl border border-gray-200 p-4">
              <p class="text-xs text-gray-500">Low Stock</p>
              <p class="text-2xl font-semibold text-amber-600 mt-1">{{ lowStockCount }}</p>
            </div>
            <div class="bg-white rounded-2xl border border-gray-200 p-4">
              <p class="text-xs text-gray-500">Total Quantity</p>
              <p class="text-2xl font-semibold text-emerald-600 mt-1">{{ totalInventoryQuantity }}</p>
            </div>
          </div>

          <div class="bg-white rounded-2xl border border-gray-200 p-5">
            <h2 class="text-base font-semibold text-gray-900 mb-4">{{ editingInventoryId ? 'Edit Inventory Item' : 'Add Inventory Item' }}</h2>
            <form class="grid grid-cols-1 md:grid-cols-5 gap-3" @submit.prevent="saveInventoryItem">
              <input v-model="inventoryForm.item_name" type="text" placeholder="Item Name" class="px-3 py-2 rounded-lg border border-gray-300 text-sm" required />
              <input v-model.number="inventoryForm.quantity" type="number" min="0" placeholder="Quantity" class="px-3 py-2 rounded-lg border border-gray-300 text-sm" required />
              <select v-model="inventoryForm.unit" class="px-3 py-2 rounded-lg border border-gray-300 text-sm bg-white" required>
                <option disabled value="">Unit</option>
                <option value="kg">kg</option>
                <option value="liter">liter</option>
                <option value="piece">piece</option>
              </select>
              <input v-model.number="inventoryForm.reorder_level" type="number" min="0" placeholder="Reorder Level" class="px-3 py-2 rounded-lg border border-gray-300 text-sm" />
              <div class="md:col-span-1 flex items-center gap-2">
                <button :disabled="inventorySaving" class="w-full px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 disabled:opacity-60">
                  {{ inventorySaving ? 'Saving…' : (editingInventoryId ? 'Save' : 'Add') }}
                </button>
              </div>
              <div class="md:col-span-5 flex items-center gap-3">
                <button v-if="editingInventoryId" type="button" @click="cancelInventoryEdit" class="px-4 py-2 rounded-lg bg-gray-100 text-gray-700 text-sm font-medium hover:bg-gray-200">
                  Cancel
                </button>
                <span v-if="inventoryError" class="text-sm text-red-600">{{ inventoryError }}</span>
              </div>
            </form>
          </div>

          <div class="bg-white rounded-2xl border border-gray-200">
            <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
              <div>
                <h2 class="text-base font-semibold text-gray-900">Inventory Items</h2>
                <p class="text-sm text-gray-500">Track stock levels and reorder points</p>
              </div>
              <button @click="loadInventory" class="text-xs text-indigo-600 hover:text-indigo-800 font-medium">Refresh</button>
            </div>
            <div v-if="inventoryLoading" class="p-8 text-center text-gray-400">Loading inventory…</div>
            <div v-else class="overflow-x-auto">
              <table class="min-w-full text-sm">
                <thead class="bg-gray-50 text-gray-600">
                  <tr>
                    <th class="text-left font-medium px-5 py-3">Item</th>
                    <th class="text-right font-medium px-5 py-3">Quantity</th>
                    <th class="text-left font-medium px-5 py-3">Unit</th>
                    <th class="text-right font-medium px-5 py-3">Reorder</th>
                    <th class="text-left font-medium px-5 py-3">Stock Status</th>
                    <th class="text-left font-medium px-5 py-3">Updated</th>
                    <th class="text-right font-medium px-5 py-3">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="item in inventoryItems" :key="item.id" class="border-t border-gray-100 hover:bg-gray-50">
                    <td class="px-5 py-3 font-medium text-gray-900">{{ item.item_name }}</td>
                    <td class="px-5 py-3 text-right text-gray-700">{{ item.quantity }}</td>
                    <td class="px-5 py-3 text-gray-700">{{ item.unit }}</td>
                    <td class="px-5 py-3 text-right text-gray-700">{{ item.reorder_level ?? '—' }}</td>
                    <td class="px-5 py-3">
                      <span class="inline-flex px-2.5 py-1 rounded-full text-xs font-medium"
                        :class="isLowStock(item) ? 'bg-red-50 text-red-700 border border-red-200' : 'bg-green-50 text-green-700 border border-green-200'">
                        {{ isLowStock(item) ? 'Low Stock' : 'In Stock' }}
                      </span>
                    </td>
                    <td class="px-5 py-3 text-gray-500 text-xs">{{ item.last_updated ? formatDate(item.last_updated) : '—' }}</td>
                    <td class="px-5 py-3 text-right">
                      <div class="inline-flex gap-2">
                        <button @click="beginInventoryEdit(item)" class="px-3 py-1.5 rounded-lg border border-gray-200 text-xs font-medium text-gray-700 hover:bg-gray-50">
                          Edit
                        </button>
                        <button @click="deleteInventoryItem(item)" :disabled="inventoryActionLoadingId === item.id" class="px-3 py-1.5 rounded-lg bg-red-50 text-red-700 border border-red-200 text-xs font-medium hover:bg-red-100 disabled:opacity-60">
                          Delete
                        </button>
                      </div>
                    </td>
                  </tr>
                  <tr v-if="inventoryItems.length === 0"><td colspan="7" class="px-5 py-8 text-center text-gray-400">No inventory items yet</td></tr>
                </tbody>
              </table>
            </div>
          </div>
        </section>

        <!-- ── STAFF & SHIFTS ─────────────────────────────────── -->
        <section v-else-if="activeSectionId === 'staff'" class="space-y-6">
          <div class="bg-white rounded-2xl border border-gray-200 p-5">
            <h2 class="text-base font-semibold text-gray-900 mb-4">{{ editingStaffId ? 'Edit Staff' : 'Create Staff' }}</h2>
            <form class="grid grid-cols-1 md:grid-cols-5 gap-3" @submit.prevent="saveStaff">
              <input v-model="staffForm.name" type="text" placeholder="Name" class="px-3 py-2 rounded-lg border border-gray-300 text-sm" required />
              <input v-model="staffForm.email" type="email" placeholder="Email" class="px-3 py-2 rounded-lg border border-gray-300 text-sm" required />
              <input v-model="staffForm.ph_no" type="text" placeholder="Phone" class="px-3 py-2 rounded-lg border border-gray-300 text-sm" required />
              <input v-model="staffForm.password" type="password" :placeholder="editingStaffId ? 'New Password (optional)' : 'Password'" class="px-3 py-2 rounded-lg border border-gray-300 text-sm" :required="!editingStaffId" />
              <select v-model="staffForm.role_name" class="px-3 py-2 rounded-lg border border-gray-300 text-sm" required>
                <option disabled value="">Role</option>
                <option v-for="role in staffRoles" :key="role" :value="role">{{ role }}</option>
              </select>
              <div class="md:col-span-5 flex items-center gap-3">
                <button :disabled="creatingStaff" class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 disabled:opacity-60">
                  {{ creatingStaff ? (editingStaffId ? 'Saving…' : 'Creating…') : (editingStaffId ? 'Save Changes' : 'Create Staff') }}
                </button>
                <button v-if="editingStaffId" type="button" @click="cancelStaffEdit" class="px-4 py-2 rounded-lg bg-gray-100 text-gray-700 text-sm font-medium hover:bg-gray-200">
                  Cancel
                </button>
                <span v-if="staffError" class="text-sm text-red-600">{{ staffError }}</span>
              </div>
            </form>
          </div>

          <div class="bg-white rounded-2xl border border-gray-200">
            <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
              <div>
                <h2 class="text-base font-semibold text-gray-900">Staff List</h2>
                <p class="text-sm text-gray-500">Current team in this restaurant</p>
              </div>
              <button @click="loadStaff" class="text-xs text-indigo-600 hover:text-indigo-800 font-medium">Refresh</button>
            </div>
            <div v-if="staffLoading" class="p-8 text-center text-gray-400">Loading staff…</div>
            <div v-else class="overflow-x-auto">
              <table class="min-w-full text-sm">
                <thead class="bg-gray-50 text-gray-600">
                  <tr>
                    <th class="text-left font-medium px-5 py-3">Name</th>
                    <th class="text-left font-medium px-5 py-3">Email</th>
                    <th class="text-left font-medium px-5 py-3">Phone</th>
                    <th class="text-left font-medium px-5 py-3">Role</th>
                    <th class="text-left font-medium px-5 py-3">Status</th>
                    <th class="text-right font-medium px-5 py-3">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="staff in staffMembers" :key="staff.id" class="border-t border-gray-100 hover:bg-gray-50">
                    <td class="px-5 py-3 font-medium text-gray-900">{{ staff.name }}</td>
                    <td class="px-5 py-3 text-gray-600">{{ staff.email }}</td>
                    <td class="px-5 py-3 text-gray-600">{{ staff.ph_no }}</td>
                    <td class="px-5 py-3 text-gray-700">{{ staff.role }}</td>
                    <td class="px-5 py-3">
                      <span class="inline-flex px-2.5 py-1 rounded-full text-xs font-medium"
                        :class="staff.blocked ? 'bg-red-50 text-red-700 border border-red-200' : 'bg-green-50 text-green-700 border border-green-200'">
                        {{ staff.blocked ? 'Blocked' : 'Active' }}
                      </span>
                    </td>
                    <td class="px-5 py-3 text-right">
                      <div class="inline-flex flex-wrap justify-end gap-2">
                        <button @click="beginEditStaff(staff)" class="px-3 py-1.5 rounded-lg border border-gray-200 text-xs font-medium text-gray-700 hover:bg-gray-50">
                          Edit
                        </button>
                        <button
                          @click="staff.blocked ? unblockStaff(staff) : blockStaff(staff)"
                          :disabled="staffActionLoadingId === staff.id"
                          class="px-3 py-1.5 rounded-lg text-xs font-medium border disabled:opacity-60"
                          :class="staff.blocked ? 'bg-green-50 text-green-700 border-green-200 hover:bg-green-100' : 'bg-yellow-50 text-yellow-700 border-yellow-200 hover:bg-yellow-100'"
                        >
                          {{ staffActionLoadingId === staff.id ? 'Working…' : (staff.blocked ? 'Unblock' : 'Block') }}
                        </button>
                        <button
                          @click="deleteStaff(staff)"
                          :disabled="staffActionLoadingId === staff.id"
                          class="px-3 py-1.5 rounded-lg bg-red-50 text-red-700 border border-red-200 text-xs font-medium hover:bg-red-100 disabled:opacity-60"
                        >
                          Delete
                        </button>
                      </div>
                    </td>
                  </tr>
                  <tr v-if="staffMembers.length === 0"><td colspan="6" class="px-5 py-8 text-center text-gray-400">No staff found</td></tr>
                </tbody>
              </table>
            </div>
          </div>
        </section>

        <!-- ── TABLES & ORDERS ───────────────────────────────────── -->
        <section v-else-if="activeSectionId === 'tables'" class="space-y-6">
          <ManagerTableView :restaurant-id="restaurantId" />
          <div class="bg-white rounded-2xl border border-gray-200">
            <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
              <div><h2 class="text-base font-semibold text-gray-900">Past Orders</h2><p class="text-sm text-gray-500">Latest 50 orders</p></div>
              <button @click="loadPastOrders" class="text-xs text-indigo-600 hover:text-indigo-800 font-medium">Refresh</button>
            </div>
            <div v-if="ordersLoading" class="p-8 text-center text-gray-400">Loading…</div>
            <div v-else class="overflow-x-auto">
              <table class="min-w-full text-sm">
                <thead class="bg-gray-50 text-gray-600">
                  <tr>
                    <th class="text-left font-medium px-5 py-3">Item</th>
                    <th class="text-center font-medium px-5 py-3">Qty</th>
                    <th class="text-right font-medium px-5 py-3">Amount</th>
                    <th class="text-left font-medium px-5 py-3">Table</th>
                    <th class="text-left font-medium px-5 py-3">Phone</th>
                    <th class="text-left font-medium px-5 py-3">Status</th>
                    <th class="text-left font-medium px-5 py-3">Time</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="order in pastOrders" :key="order.id" class="border-t border-gray-100 hover:bg-gray-50">
                    <td class="px-5 py-3 font-medium text-gray-900">{{ order.menu_name }}</td>
                    <td class="px-5 py-3 text-center text-gray-600">{{ order.quantity }}</td>
                    <td class="px-5 py-3 text-right font-medium text-gray-900">{{ order.amount.toFixed(2) }}</td>
                    <td class="px-5 py-3 text-gray-600">{{ order.table_no ? `T${order.table_no}` : 'Takeaway' }}</td>
                    <td class="px-5 py-3 text-gray-600">{{ order.customer_ph_no }}</td>
                    <td class="px-5 py-3"><span class="inline-flex px-2.5 py-1 rounded-full text-xs font-medium" :class="orderStatusClass(order.status)">{{ order.status }}</span></td>
                    <td class="px-5 py-3 text-gray-500 text-xs">{{ formatDate(order.created_at) }}</td>
                  </tr>
                  <tr v-if="pastOrders.length === 0"><td colspan="7" class="px-5 py-8 text-center text-gray-400">No orders yet</td></tr>
                </tbody>
              </table>
            </div>
          </div>
        </section>

        <!-- ── KITCHEN DISPLAY ───────────────────────────────────── -->
        <section v-else-if="activeSectionId === 'kitchen'" class="space-y-0 -mx-6 -my-6">
          <ManagerKitchenView :restaurant-id="restaurantId" />
        </section>

        <!-- ── BILLING ────────────────────────────────────────────── -->
        <section v-else-if="activeSectionId === 'billing'" class="space-y-6">
          <ManagerCashierView :restaurant-id="restaurantId" />
          <div class="bg-white rounded-2xl border border-gray-200">
            <div class="flex items-center justify-between px-5 py-4 border-b border-gray-200">
              <div><h2 class="text-base font-semibold text-gray-900">Bills History</h2><p class="text-sm text-gray-500">Latest 50 bills</p></div>
              <button @click="loadBills" class="text-xs text-indigo-600 hover:text-indigo-800 font-medium">Refresh</button>
            </div>
            <div v-if="billsLoading" class="p-8 text-center text-gray-400">Loading…</div>
            <div v-else class="overflow-x-auto">
              <table class="min-w-full text-sm">
                <thead class="bg-gray-50 text-gray-600">
                  <tr>
                    <th class="text-left font-medium px-5 py-3">Bill ID</th>
                    <th class="text-left font-medium px-5 py-3">Table</th>
                    <th class="text-left font-medium px-5 py-3">Phone</th>
                    <th class="text-right font-medium px-5 py-3">Total</th>
                    <th class="text-right font-medium px-5 py-3">Tax</th>
                    <th class="text-right font-medium px-5 py-3">Final</th>
                    <th class="text-left font-medium px-5 py-3">Payment</th>
                    <th class="text-left font-medium px-5 py-3">Status</th>
                    <th class="text-left font-medium px-5 py-3">Date</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="bill in bills" :key="bill.id" class="border-t border-gray-100 hover:bg-gray-50">
                    <td class="px-5 py-3 font-mono text-xs text-gray-500">{{ bill.id.slice(0,8).toUpperCase() }}</td>
                    <td class="px-5 py-3 text-gray-700">{{ bill.table_no ? `T${bill.table_no}` : 'Takeaway' }}</td>
                    <td class="px-5 py-3 text-gray-600">{{ bill.customer_ph_no }}</td>
                    <td class="px-5 py-3 text-right text-gray-700">{{ bill.total_amount.toFixed(2) }}</td>
                    <td class="px-5 py-3 text-right text-gray-500">{{ bill.tax_amount.toFixed(2) }}</td>
                    <td class="px-5 py-3 text-right font-semibold text-gray-900">{{ bill.final_amount.toFixed(2) }}</td>
                    <td class="px-5 py-3 text-gray-600 capitalize">{{ bill.payment_method }}</td>
                    <td class="px-5 py-3">
                      <span class="inline-flex px-2.5 py-1 rounded-full text-xs font-medium"
                        :class="bill.payment_status ? 'bg-green-50 text-green-700 border border-green-200' : 'bg-yellow-50 text-yellow-700 border border-yellow-200'">
                        {{ bill.payment_status ? 'Paid' : 'Pending' }}
                      </span>
                    </td>
                    <td class="px-5 py-3 text-gray-500 text-xs">{{ formatDate(bill.created_at) }}</td>
                  </tr>
                  <tr v-if="bills.length === 0"><td colspan="9" class="px-5 py-8 text-center text-gray-400">No bills yet</td></tr>
                </tbody>
              </table>
            </div>
          </div>
        </section>

        <!-- ── FALLBACK ──────────────────────────────────────────── -->
        <section v-else class="bg-white rounded-2xl border border-gray-200 p-8 text-center text-gray-400">
          Coming soon.
        </section>

      </main>
    </div>

    <!-- ══ DISH MODAL ════════════════════════════════════════════ -->
    <Teleport to="body">
      <div v-if="isModalOpen" class="fixed inset-0 z-50 overflow-y-auto">
        <div class="absolute inset-0 bg-black/40" @click="closeModal" />

        <div class="relative mx-auto my-10 w-[92%] max-w-3xl">
          <div class="bg-white rounded-2xl border border-gray-200 overflow-hidden shadow-xl">

            <!-- Modal header -->
            <div class="flex items-center justify-between px-6 py-4 border-b border-gray-200">
              <h3 class="text-base font-semibold text-gray-900">
                {{ draft.id ? 'Edit Dish' : 'New Dish' }}
              </h3>
              <button @click="closeModal"
                class="px-3 py-1.5 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50">
                Close
              </button>
            </div>

            <!-- Modal body -->
            <div class="p-6 grid grid-cols-1 lg:grid-cols-3 gap-6">

              <!-- Left col: image + availability -->
              <div class="space-y-4">
                <!-- Image preview -->
                <div class="h-44 rounded-2xl border border-dashed border-gray-300 bg-gray-50 flex items-center justify-center overflow-hidden">
                  <img
                    v-if="draft.image_base64"
                    :src="draft.image_base64.startsWith('data:') ? draft.image_base64 : `data:image/jpeg;base64,${draft.image_base64}`"
                    class="w-full h-full object-cover rounded-2xl"
                    alt=""
                  />
                  <span v-else class="text-sm text-gray-400">Image preview</span>
                </div>

                <!-- Image upload -->
                <div>
                  <label class="block text-xs font-medium text-gray-600 mb-1">Upload Image</label>
                  <input
                    type="file"
                    accept="image/*"
                    class="block w-full text-xs text-gray-600 file:mr-3 file:py-1.5 file:px-3 file:rounded-lg file:border-0 file:text-xs file:bg-indigo-50 file:text-indigo-700 hover:file:bg-indigo-100"
                    @change="onImageUpload"
                  />
                  <p class="text-xs text-gray-400 mt-1">Stored as base64 in DB</p>
                </div>

                <!-- Availability toggle -->
                <label class="flex items-center gap-3 cursor-pointer">
                  <div
                    class="relative w-10 h-6 rounded-full transition"
                    :class="draft.is_available ? 'bg-indigo-600' : 'bg-gray-300'"
                    @click="draft.is_available = !draft.is_available"
                  >
                    <div class="absolute top-1 left-1 w-4 h-4 bg-white rounded-full shadow transition-transform"
                      :class="draft.is_available ? 'translate-x-4' : 'translate-x-0'" />
                  </div>
                  <span class="text-sm text-gray-700">{{ draft.is_available ? 'Available' : 'Unavailable' }}</span>
                </label>
              </div>

              <!-- Right col: form fields -->
              <div class="lg:col-span-2 space-y-4">

                <div>
                  <label class="block text-xs font-medium text-gray-600 mb-1">Dish Name *</label>
                  <input v-model="draft.name" type="text"
                    class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                    placeholder="e.g. Paneer Tikka" />
                </div>

                <div>
                  <label class="block text-xs font-medium text-gray-600 mb-1">Description</label>
                  <textarea v-model="draft.description" rows="2"
                    class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200 resize-none"
                    placeholder="Short description…" />
                </div>

                <div>
                  <label class="block text-xs font-medium text-gray-600 mb-1">Price (₹) *</label>
                  <input v-model.number="draft.price" type="number" min="0.01" step="0.01"
                    class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200" />
                </div>

                <!-- Raw Materials (JSONB) -->
                <div class="rounded-2xl border border-gray-200 overflow-hidden">
                  <div class="flex items-center justify-between px-4 py-3 border-b border-gray-200 bg-gray-50">
                    <div>
                      <div class="text-sm font-semibold text-gray-900">Raw Materials</div>
                      <div class="text-xs text-gray-500">Stored as JSONB</div>
                    </div>
                    <button type="button"
                      class="px-3 py-1.5 rounded-lg border border-gray-300 text-xs text-gray-700 hover:bg-white"
                      @click="addRawMaterial">+ Add
                    </button>
                  </div>

                  <div class="overflow-x-auto">
                    <table class="min-w-full text-sm">
                      <thead class="bg-gray-50 text-gray-600">
                        <tr>
                          <th class="text-left font-medium px-4 py-2">Ingredient</th>
                          <th class="text-left font-medium px-4 py-2">Quantity</th>
                          <th class="text-right font-medium px-4 py-2">–</th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr v-for="(rm, idx) in draft.raw_materials" :key="idx" class="border-t border-gray-100">
                          <td class="px-4 py-2">
                            <input v-model="rm.name" type="text" placeholder="e.g. Paneer"
                              class="w-full px-2 py-1.5 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200" />
                          </td>
                          <td class="px-4 py-2">
                            <input v-model="rm.quantity" type="text" placeholder="e.g. 200g"
                              class="w-full px-2 py-1.5 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200" />
                          </td>
                          <td class="px-4 py-2 text-right">
                            <button @click="removeRawMaterial(idx)"
                              class="text-xs text-red-500 hover:text-red-700">Remove</button>
                          </td>
                        </tr>
                        <tr v-if="draft.raw_materials.length === 0" class="border-t border-gray-100">
                          <td colspan="3" class="px-4 py-5 text-center text-gray-400 text-xs">No raw materials added</td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                </div>

                <p v-if="modalError" class="text-red-500 text-sm">{{ modalError }}</p>

                <!-- Actions -->
                <div class="flex items-center justify-end gap-3 pt-1">
                  <button @click="closeModal"
                    class="px-4 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50">
                    Cancel
                  </button>
                  <button v-if="draft.id" @click="confirmDelete"
                    class="px-4 py-2 rounded-lg border border-red-200 text-sm text-red-600 hover:bg-red-50">
                    Delete
                  </button>
                  <button @click="saveItem" :disabled="saving"
                    class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 disabled:opacity-60 transition">
                    {{ saving ? 'Saving…' : 'Save' }}
                  </button>
                </div>

              </div>
            </div>

          </div>
        </div>
      </div>
    </Teleport>

  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, reactive, watch, nextTick } from 'vue'
import { Chart, registerables } from 'chart.js'
Chart.register(...registerables)
import AdminSidebar from '../../components/admin/AdminSidebar.vue'
import AdminTopbar from '../../components/admin/AdminTopbar.vue'
import SummaryCards from '../../components/admin/SummaryCards.vue'
import ManagerTableView from '../../components/manager/ManagerTableView.vue'
import ManagerKitchenView from '../../components/manager/ManagerKitchenView.vue'
import ManagerCashierView from '../../components/manager/ManagerCashierView.vue'
import { api } from '../../composables/useApi'

// ── Sidebar ───────────────────────────────────────────────────────────────────
const sections = [
  { id: 'dashboard', label: 'Dashboard' },
  { id: 'menu',      label: 'Menu' },
  { id: 'inventory', label: 'Inventory' },
  { id: 'staff',     label: 'Staff & Shifts' },
  { id: 'tables',    label: 'Tables & Orders' },
  { id: 'kitchen',   label: 'Kitchen Display' },
  { id: 'billing',   label: 'Billing' },
]
const activeSectionId = ref('dashboard')

// ── Restaurant context ────────────────────────────────────────────────────────
const restaurantId = ref<string>(localStorage.getItem('restaurant_id') ?? '')

// ── Types ─────────────────────────────────────────────────────────────────────
type RawMaterial = { name: string; quantity: string }

type MenuItem = {
  id: string
  restaurant_id: string
  name: string
  description: string | null
  price: number
  is_available: boolean
  image_base64: string
  is_deleted: boolean
  raw_materials: RawMaterial[] | null
}

type InventoryItem = {
  id: string
  restaurant_id: string
  item_name: string
  quantity: number
  unit: string
  reorder_level: number | null
  last_updated: string | null
}

type StaffMember = {
  id: string
  name: string
  email: string
  ph_no: string
  blocked: boolean
  status: string | null
  role: string
  restaurant_id: string | null
}

// ── Menu state ────────────────────────────────────────────────────────────────
const menuItems   = ref<MenuItem[]>([])
const menuLoading = ref(false)
const menuQuery   = ref('')
const showUnavailable = ref(true)

const inventoryItems = ref<InventoryItem[]>([])
const inventoryLoading = ref(false)
const inventorySaving = ref(false)
const inventoryError = ref('')
const editingInventoryId = ref<string | null>(null)
const inventoryActionLoadingId = ref('')
const inventoryForm = reactive({
  item_name: '',
  quantity: 0,
  unit: '',
  reorder_level: null as number | null,
})

function normalizeInventoryUnit(value: string) {
  const unit = value.trim().toLowerCase()
  if (unit === 'ltr' || unit === 'l' || unit === 'litre') return 'liter'
  if (unit === 'pcs' || unit === 'pc' || unit === 'pieces') return 'piece'
  return unit
}

const totalInventoryQuantity = computed(() =>
  inventoryItems.value.reduce((sum, item) => sum + Number(item.quantity || 0), 0)
)

function isLowStock(item: InventoryItem) {
  return item.reorder_level !== null && item.quantity <= item.reorder_level
}

const lowStockCount = computed(() => inventoryItems.value.filter((item) => isLowStock(item)).length)

function resetInventoryForm() {
  editingInventoryId.value = null
  Object.assign(inventoryForm, {
    item_name: '',
    quantity: 0,
    unit: '',
    reorder_level: null,
  })
}

function cancelInventoryEdit() {
  inventoryError.value = ''
  resetInventoryForm()
}

function beginInventoryEdit(item: InventoryItem) {
  editingInventoryId.value = item.id
  inventoryError.value = ''
  Object.assign(inventoryForm, {
    item_name: item.item_name,
    quantity: item.quantity,
    unit: item.unit,
    reorder_level: item.reorder_level,
  })
}

async function loadInventory() {
  if (!restaurantId.value) return
  inventoryLoading.value = true
  inventoryError.value = ''
  try {
    const { data } = await api.get<InventoryItem[]>('/manager/inventory', {
      params: { restaurant_id: restaurantId.value },
    })
    inventoryItems.value = data
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } } }
    inventoryError.value = err?.response?.data?.detail ?? 'Failed to load inventory.'
  } finally {
    inventoryLoading.value = false
  }
}

async function saveInventoryItem() {
  if (!restaurantId.value) {
    inventoryError.value = 'Restaurant ID missing.'
    return
  }
  const normalizedUnit = normalizeInventoryUnit(inventoryForm.unit)
  if (!inventoryForm.item_name.trim() || !normalizedUnit) {
    inventoryError.value = 'Item name and unit are required.'
    return
  }
  if (inventoryForm.quantity < 0) {
    inventoryError.value = 'Quantity cannot be negative.'
    return
  }
  if (inventoryForm.reorder_level !== null && inventoryForm.reorder_level < 0) {
    inventoryError.value = 'Reorder level cannot be negative.'
    return
  }

  inventorySaving.value = true
  inventoryError.value = ''
  const payload = {
    item_name: inventoryForm.item_name.trim(),
    quantity: Number(inventoryForm.quantity),
    unit: normalizedUnit,
    reorder_level: inventoryForm.reorder_level,
  }

  try {
    if (editingInventoryId.value) {
      await api.put(`/manager/inventory/${editingInventoryId.value}`, payload)
    } else {
      await api.post('/manager/inventory', {
        restaurant_id: restaurantId.value,
        ...payload,
      })
    }
    resetInventoryForm()
    await loadInventory()
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } } }
    inventoryError.value = err?.response?.data?.detail ?? (editingInventoryId.value ? 'Failed to update inventory item.' : 'Failed to create inventory item.')
  } finally {
    inventorySaving.value = false
  }
}

async function deleteInventoryItem(item: InventoryItem) {
  if (!confirm(`Delete inventory item ${item.item_name}?`)) return
  inventoryActionLoadingId.value = item.id
  try {
    await api.delete(`/manager/inventory/${item.id}`)
    inventoryItems.value = inventoryItems.value.filter((x) => x.id !== item.id)
    if (editingInventoryId.value === item.id) {
      resetInventoryForm()
    }
  } catch {
    inventoryError.value = 'Failed to delete inventory item.'
  } finally {
    inventoryActionLoadingId.value = ''
  }
}

type VegFilterVal = 'all' | 'veg' | 'nonveg'
const vegFilter = ref<VegFilterVal>('all')
const vegFilters: Array<{ value: VegFilterVal; label: string }> = [
  { value: 'all',    label: 'All'     },
  { value: 'veg',    label: 'Veg'     },
  { value: 'nonveg', label: 'Non-Veg' },
]

// NOTE: your schema has no is_veg column yet.
// These filter buttons will be functional once you add it to the DB.
// For now vegFilter only affects "all" (no-op for veg/nonveg).
const filteredItems = computed(() => {
  const q = menuQuery.value.trim().toLowerCase()
  return menuItems.value
    .filter((i) => showUnavailable.value ? true : i.is_available)
    .filter((i) => (q ? i.name.toLowerCase().includes(q) : true))
})

const summaryCards = computed(() => [
  { label: 'Total Revenue', value: dashStats.value ? '₹' + dashStats.value.total_revenue.toLocaleString('en-IN') : '₹0', helper: 'Last 30 days' },
  { label: 'Total Orders',  value: dashStats.value ? String(dashStats.value.total_orders) : '0', helper: 'Last 30 days' },
  { label: 'Menu Items',    value: String(menuItems.value.length), helper: 'Active dishes' },
  { label: 'Avg Price',     value: menuItems.value.length ? '₹' + (menuItems.value.reduce((s, i) => s + i.price, 0) / menuItems.value.length).toFixed(0) : '₹0', helper: 'Across all items' },
])

// ── Staff state ───────────────────────────────────────────────────────────────
const staffMembers = ref<StaffMember[]>([])
const staffLoading = ref(false)
const creatingStaff = ref(false)
const editingStaffId = ref<string | null>(null)
const staffActionLoadingId = ref('')
const staffError = ref('')
const staffRoles = ref<string[]>(['manager', 'wait_staff', 'kitchen_staff', 'biller', 'cashier'])
const staffForm = reactive({
  name: '',
  email: '',
  ph_no: '',
  password: '',
  role_name: 'wait_staff',
})

function resetStaffForm() {
  editingStaffId.value = null
  Object.assign(staffForm, { name: '', email: '', ph_no: '', password: '', role_name: 'wait_staff' })
}

function cancelStaffEdit() {
  staffError.value = ''
  resetStaffForm()
}

async function loadStaffRoles() {
  try {
    const { data } = await api.get<Array<{ id: string; name: string }>>('/manager/roles')
    if (data?.length) staffRoles.value = data.map((r) => r.name)
  } catch {
    // Keep default roles for resiliency if endpoint is unavailable.
  }
}

async function loadStaff() {
  if (!restaurantId.value) return
  staffLoading.value = true
  staffError.value = ''
  try {
    const { data } = await api.get<StaffMember[]>('/manager/staff', {
      params: { restaurant_id: restaurantId.value },
    })
    staffMembers.value = data
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } } }
    staffError.value = err?.response?.data?.detail ?? 'Failed to load staff.'
  } finally {
    staffLoading.value = false
  }
}

function beginEditStaff(staff: StaffMember) {
  editingStaffId.value = staff.id
  staffError.value = ''
  Object.assign(staffForm, {
    name: staff.name,
    email: staff.email,
    ph_no: staff.ph_no,
    password: '',
    role_name: staff.role,
  })
}

async function saveStaff() {
  if (!restaurantId.value) {
    staffError.value = 'Restaurant ID missing.'
    return
  }
  if (!staffForm.name.trim() || !staffForm.email.trim() || !staffForm.ph_no.trim() || !staffForm.role_name) {
    staffError.value = 'Please fill all required staff fields.'
    return
  }
  if (!editingStaffId.value && !staffForm.password) {
    staffError.value = 'Password is required for new staff.'
    return
  }
  staffError.value = ''
  creatingStaff.value = true
  try {
    const payload: Record<string, string> = {
      name: staffForm.name.trim(),
      email: staffForm.email.trim(),
      ph_no: staffForm.ph_no.trim(),
      role_name: staffForm.role_name,
    }
    if (editingStaffId.value) {
      if (staffForm.password.trim()) payload.password = staffForm.password
      await api.put(`/manager/staff/${editingStaffId.value}`, payload)
    } else {
      await api.post('/manager/staff', {
        restaurant_id: restaurantId.value,
        ...payload,
        password: staffForm.password,
      })
    }
    resetStaffForm()
    await loadStaff()
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } } }
    staffError.value = err?.response?.data?.detail ?? (editingStaffId.value ? 'Failed to update staff.' : 'Failed to create staff.')
  } finally {
    creatingStaff.value = false
  }
}

async function blockStaff(staff: StaffMember) {
  staffActionLoadingId.value = staff.id
  try {
    const { data } = await api.patch<{ id: string; blocked: boolean; status: string }>(`/manager/staff/${staff.id}/block`)
    const target = staffMembers.value.find((item) => item.id === staff.id)
    if (target) {
      target.blocked = data.blocked
      target.status = data.status
    }
  } catch {
    staffError.value = 'Failed to block staff.'
  } finally {
    staffActionLoadingId.value = ''
  }
}

async function unblockStaff(staff: StaffMember) {
  staffActionLoadingId.value = staff.id
  try {
    const { data } = await api.patch<{ id: string; blocked: boolean; status: string }>(`/manager/staff/${staff.id}/unblock`)
    const target = staffMembers.value.find((item) => item.id === staff.id)
    if (target) {
      target.blocked = data.blocked
      target.status = data.status
    }
  } catch {
    staffError.value = 'Failed to unblock staff.'
  } finally {
    staffActionLoadingId.value = ''
  }
}

async function deleteStaff(staff: StaffMember) {
  if (!confirm(`Delete ${staff.name}? This will hide the staff member from the list.`)) return
  staffActionLoadingId.value = staff.id
  try {
    await api.delete(`/manager/staff/${staff.id}`)
    staffMembers.value = staffMembers.value.filter((item) => item.id !== staff.id)
    if (editingStaffId.value === staff.id) {
      resetStaffForm()
    }
  } catch {
    staffError.value = 'Failed to delete staff.'
  } finally {
    staffActionLoadingId.value = ''
  }
}

async function loadMenu() {
  if (!restaurantId.value) return
  menuLoading.value = true
  try {
    const { data } = await api.get<MenuItem[]>('/manager/menu', {
      params: {
        restaurant_id: restaurantId.value,
        include_unavailable: true,
      },
    })
    menuItems.value = data
  } finally {
    menuLoading.value = false
  }
}

async function toggleAvailability(item: MenuItem) {
  try {
    const { data } = await api.patch<{ id: string; is_available: boolean }>(
      `/manager/menu/${item.id}/toggle-availability`
    )
    const target = menuItems.value.find((i) => i.id === item.id)
    if (target) target.is_available = data.is_available
  } catch {
    alert('Failed to toggle availability.')
  }
}

// ── Modal ─────────────────────────────────────────────────────────────────────
const isModalOpen = ref(false)
const saving      = ref(false)
const modalError  = ref('')

const draft = reactive<{
  id: string | null
  name: string
  description: string
  price: number
  is_available: boolean
  image_base64: string
  raw_materials: RawMaterial[]
}>({
  id: null, name: '', description: '', price: 0,
  is_available: true, image_base64: '', raw_materials: [],
})

function openNewItem() {
  Object.assign(draft, {
    id: null, name: '', description: '', price: 0,
    is_available: true, image_base64: '', raw_materials: [],
  })
  modalError.value = ''
  isModalOpen.value = true
}

// raw_materials from DB can be:
//   null
//   [] (empty array)
//   [{name, quantity}, ...]  (correct format)
//   {"ingredients": ["flour", "butter"]}  (legacy dict format)
//   {"ingredients": [{name, quantity}]}   (legacy dict with objects)
function normaliseRawMaterials(raw: unknown): RawMaterial[] {
  if (!raw) return []
  // Already a proper array of objects
  if (Array.isArray(raw)) {
    return raw.map((r) => {
      if (typeof r === 'string') return { name: r, quantity: '' }
      return { name: String(r?.name ?? ''), quantity: String(r?.quantity ?? '') }
    })
  }
  // Dict format: { ingredients: [...] }
  if (typeof raw === 'object') {
    const dict = raw as Record<string, unknown>
    const list = dict.ingredients ?? dict.items ?? dict.raw_materials ?? Object.values(dict)[0]
    if (Array.isArray(list)) {
      return list.map((r) => {
        if (typeof r === 'string') return { name: r, quantity: '' }
        return { name: String((r as Record<string, unknown>)?.name ?? ''), quantity: String((r as Record<string, unknown>)?.quantity ?? '') }
      })
    }
  }
  return []
}

function openEditItem(item: MenuItem) {
  Object.assign(draft, {
    id: item.id,
    name: item.name,
    description: item.description ?? '',
    price: item.price,
    is_available: item.is_available,
    image_base64: item.image_base64 ?? '',
    raw_materials: normaliseRawMaterials(item.raw_materials),
  })
  modalError.value = ''
  isModalOpen.value = true
}

function closeModal() { isModalOpen.value = false }

function addRawMaterial()           { draft.raw_materials.push({ name: '', quantity: '' }) }
function removeRawMaterial(i: number) { draft.raw_materials.splice(i, 1) }

function onImageUpload(event: Event) {
  const file = (event.target as HTMLInputElement).files?.[0]
  if (!file) return
  const reader = new FileReader()
  reader.onload = (e) => {
    draft.image_base64 = (e.target?.result as string) ?? ''
  }
  reader.readAsDataURL(file)
}

async function saveItem() {
  if (!draft.name.trim())    { modalError.value = 'Name is required.';           return }
  if (draft.price <= 0)      { modalError.value = 'Price must be greater than 0.'; return }
  if (!restaurantId.value)   { modalError.value = 'Restaurant ID missing.';       return }

  modalError.value = ''
  saving.value = true

  const payload = {
    restaurant_id: restaurantId.value,
    name:          draft.name.trim(),
    description:   draft.description || null,
    price:         draft.price,
    is_available:  draft.is_available,
    image_base64:  draft.image_base64,
    raw_materials: draft.raw_materials.length ? draft.raw_materials : null,
  }

  try {
    if (draft.id) {
      // Update
      const { data } = await api.put<MenuItem>(`/manager/menu/${draft.id}`, payload)
      const idx = menuItems.value.findIndex((i) => i.id === draft.id)
      if (idx >= 0) menuItems.value[idx] = data
    } else {
      // Create
      const { data } = await api.post<MenuItem>('/manager/menu', payload)
      menuItems.value.push(data)
    }
    closeModal()
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } } }
    modalError.value = err?.response?.data?.detail ?? 'Failed to save.'
  } finally {
    saving.value = false
  }
}

async function confirmDelete() {
  if (!draft.id) return
  if (!confirm('Delete this dish? (soft-delete — row is kept in DB)')) return
  try {
    await api.delete(`/manager/menu/${draft.id}`)
    menuItems.value = menuItems.value.filter((i) => i.id !== draft.id)
    closeModal()
  } catch {
    modalError.value = 'Failed to delete.'
  }
}

// ── Dashboard charts ─────────────────────────────────────────────────────────
type DashStats = {
  total_revenue: number; total_orders: number
  daily: { date: string; orders: number; revenue: number }[]
  top_items: { name: string; qty_sold: number; revenue: number }[]
  status_breakdown: { status: string; count: number }[]
}
const dashStats   = ref<DashStats | null>(null)
const dashLoading = ref(false)

const lineChartRef     = ref<HTMLCanvasElement | null>(null)
const statusChartRef   = ref<HTMLCanvasElement | null>(null)
const topItemsChartRef = ref<HTMLCanvasElement | null>(null)
let lineChart:     Chart | null = null
let statusChart:   Chart | null = null
let topItemsChart: Chart | null = null

const CHART_COLORS = ['#6366f1','#8b5cf6','#ec4899','#f59e0b','#10b981','#3b82f6','#f97316','#14b8a6']
const STATUS_COLORS: Record<string, string> = {
  pending:   '#f59e0b',
  preparing: '#3b82f6',
  ready:     '#10b981',
  completed: '#6366f1',
  done:      '#9ca3af',
  cancelled: '#ef4444',
}

async function loadDashboard() {
  if (!restaurantId.value) return
  dashLoading.value = true
  try {
    const { data } = await api.get<DashStats>(`/manager/dashboard/${restaurantId.value}`)
    dashStats.value = data
  } catch(e) {
    console.error('[Manager] loadDashboard error:', e)
  } finally {
    dashLoading.value = false
  }
}

function renderLineChart() {
  if (!lineChartRef.value || !dashStats.value?.daily?.length) return
  lineChart?.destroy()
  const daily = dashStats.value.daily
  lineChart = new Chart(lineChartRef.value, {
    type: 'line',
    data: {
      labels: daily.map((r) => new Date(r.date).toLocaleDateString('en-IN', { day: '2-digit', month: 'short' })),
      datasets: [
        {
          label: 'Revenue (₹)',
          data: daily.map((r) => r.revenue),
          borderColor: '#6366f1',
          backgroundColor: 'rgba(99,102,241,0.08)',
          tension: 0.4, fill: true, pointRadius: 3, yAxisID: 'y',
        },
        {
          label: 'Orders',
          data: daily.map((r) => r.orders),
          borderColor: '#10b981',
          backgroundColor: 'transparent',
          tension: 0.4, fill: false, pointRadius: 3, borderDash: [4,3], yAxisID: 'y1',
        },
      ],
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      interaction: { mode: 'index', intersect: false },
      plugins: {
        legend: { position: 'top', labels: { boxWidth: 12, font: { size: 11 } } },
        tooltip: { callbacks: { label: (ctx) => ctx.datasetIndex === 0 ? ` ₹${Number(ctx.raw).toLocaleString('en-IN')}` : ` ${ctx.raw} orders` } },
      },
      scales: {
        y:  { beginAtZero: true, position: 'left',  grid: { color: 'rgba(0,0,0,0.05)' }, ticks: { callback: (v) => '₹' + Number(v).toLocaleString('en-IN') } },
        y1: { beginAtZero: true, position: 'right', grid: { drawOnChartArea: false }, ticks: { stepSize: 1 } },
        x:  { grid: { display: false } },
      },
    },
  })
}

function renderStatusChart() {
  if (!statusChartRef.value || !dashStats.value?.status_breakdown?.length) return
  statusChart?.destroy()
  const sb = dashStats.value.status_breakdown
  statusChart = new Chart(statusChartRef.value, {
    type: 'doughnut',
    data: {
      labels: sb.map((r) => r.status.charAt(0).toUpperCase() + r.status.slice(1)),
      datasets: [{ data: sb.map((r) => r.count), backgroundColor: sb.map((r) => STATUS_COLORS[r.status] ?? '#9ca3af'), borderWidth: 2, borderColor: '#fff' }],
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: {
        legend: { position: 'right', labels: { boxWidth: 12, font: { size: 11 } } },
        tooltip: { callbacks: { label: (ctx) => ` ${ctx.label}: ${ctx.raw} orders` } },
      },
    },
  })
}

function renderTopItemsChart() {
  if (!topItemsChartRef.value || !dashStats.value?.top_items?.length) return
  topItemsChart?.destroy()
  const items = dashStats.value.top_items
  topItemsChart = new Chart(topItemsChartRef.value, {
    type: 'bar',
    data: {
      labels: items.map((i) => i.name.length > 16 ? i.name.slice(0,16)+'…' : i.name),
      datasets: [
        {
          label: 'Qty Sold',
          data: items.map((i) => i.qty_sold),
          backgroundColor: CHART_COLORS,
          borderRadius: 6, borderSkipped: false, yAxisID: 'y',
        },
        {
          label: 'Revenue (₹)',
          data: items.map((i) => i.revenue),
          backgroundColor: CHART_COLORS.map((c) => c + '55'),
          borderColor: CHART_COLORS,
          borderWidth: 2, borderRadius: 6, borderSkipped: false, yAxisID: 'y1',
        },
      ],
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: {
        legend: { position: 'top', labels: { boxWidth: 12, font: { size: 11 } } },
        tooltip: { callbacks: { label: (ctx) => ctx.datasetIndex === 0 ? ` ${ctx.raw} sold` : ` ₹${Number(ctx.raw).toLocaleString('en-IN')}` } },
      },
      scales: {
        y:  { beginAtZero: true, position: 'left',  grid: { color: 'rgba(0,0,0,0.05)' }, title: { display: true, text: 'Qty Sold' } },
        y1: { beginAtZero: true, position: 'right', grid: { drawOnChartArea: false }, ticks: { callback: (v) => '₹' + Number(v).toLocaleString('en-IN') } },
        x:  { grid: { display: false } },
      },
    },
  })
}

// ── Past Orders ──────────────────────────────────────────────────────────────
type PastOrder = {
  id: string; menu_name: string; price: number; quantity: number; amount: number
  table_no: number | null; status: string; customer_ph_no: string
  order_group_id: string | null; created_at: string
}
const pastOrders    = ref<PastOrder[]>([])
const ordersLoading = ref(false)

async function loadPastOrders() {
  if (!restaurantId.value) return
  ordersLoading.value = true
  try {
    const { data } = await api.get<PastOrder[]>(`/manager/orders/${restaurantId.value}`)
    pastOrders.value = data
  } finally { ordersLoading.value = false }
}

function orderStatusClass(s: string) {
  const map: Record<string, string> = {
    pending:   'bg-yellow-50 text-yellow-700 border border-yellow-200',
    preparing: 'bg-blue-50 text-blue-700 border border-blue-200',
    ready:     'bg-green-50 text-green-700 border border-green-200',
    completed: 'bg-indigo-50 text-indigo-600 border border-indigo-200',
    done:      'bg-gray-100 text-gray-500 border border-gray-200',
    cancelled: 'bg-red-50 text-red-700 border border-red-200',
  }
  return map[s] ?? 'bg-gray-100 text-gray-500'
}

function formatDate(dateStr: string) {
  return new Date(dateStr).toLocaleString('en-IN', {
    day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit'
  })
}

// ── Bills ─────────────────────────────────────────────────────────────────────
type Bill = {
  id: string; created_at: string; total_amount: number; tax_amount: number
  discount_amount: number; final_amount: number; payment_method: string
  payment_status: boolean; order_id: string; table_no: number | null
  customer_ph_no: string; order_group_id: string | null
}
const bills        = ref<Bill[]>([])
const billsLoading = ref(false)

async function loadBills() {
  if (!restaurantId.value) return
  billsLoading.value = true
  try {
    const { data } = await api.get<Bill[]>(`/manager/bills/${restaurantId.value}`)
    bills.value = data
  } finally { billsLoading.value = false }
}

watch(activeSectionId, (id) => {
  if (id === 'inventory') loadInventory()
  if (id === 'staff') {
    loadStaffRoles()
    loadStaff()
  }
  if (id === 'tables')    loadPastOrders()
  if (id === 'billing')   loadBills()
  if (id === 'dashboard') loadDashboard()
})

// Render charts after dashLoading → false and canvas is in DOM
watch(dashLoading, async (loading) => {
  if (!loading && dashStats.value) {
    await nextTick()
    await nextTick() // two ticks: first renders v-else, second mounts canvas
    renderLineChart()
    renderStatusChart()
    renderTopItemsChart()
  }
})

onMounted(() => { loadMenu(); loadInventory(); loadDashboard() })
</script>