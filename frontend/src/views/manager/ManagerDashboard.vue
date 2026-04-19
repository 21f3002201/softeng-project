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
                    @click="vegFilter = f.value as VegFilterVal">{{ f.label }}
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
        <!--- MARKETING CAMPAIGN --->
        <section v-else-if="activeSectionId === 'marketing'" class="space-y-6">
          <div class="bg-white rounded-2xl border border-gray-200 p-5 space-y-4">
            <div>
              <h2 class="text-base font-semibold text-gray-900">Marketing Campaign (Manager Only)</h2>
              <p class="text-sm text-gray-500">Creates a personalized SMS using this restaurant's customer order history.</p>
            </div>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <label class="block">
                <span class="block text-xs font-medium text-gray-600 mb-1">Customer Phone</span>
                <input
                  v-model="campaignPhone"
                  type="text"
                  placeholder="e.g. 7352075812"
                  class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
                />
              </label>
              <div class="text-xs text-gray-500 bg-gray-50 border border-gray-200 rounded-lg px-3 py-2">
                <div><span class="font-medium text-gray-700">Restaurant ID:</span> {{ restaurantId || 'N/A' }}</div>
                <div class="mt-1"><span class="font-medium text-gray-700">Message cap:</span> {{ campaignPreview?.max_chars ?? 150 }} chars</div>
              </div>
            </div>

            <div class="flex items-center gap-2">
              <button
                @click="previewCampaign"
                :disabled="campaignLoading"
                class="px-4 py-2 rounded-lg border border-indigo-200 text-indigo-700 text-sm font-medium hover:bg-indigo-50 disabled:opacity-60"
              >
                {{ campaignLoading ? 'Generating…' : 'Preview Message' }}
              </button>
              <button
                @click="sendCampaign"
                :disabled="campaignSending || !campaignPreview"
                class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 disabled:opacity-60"
              >
                {{ campaignSending ? 'Sending…' : 'Send SMS' }}
              </button>
            </div>

            <p v-if="campaignError" class="text-sm text-red-600">{{ campaignError }}</p>
            <p v-if="campaignSuccess" class="text-sm text-green-700">{{ campaignSuccess }}</p>

            <div v-if="campaignPreview" class="rounded-xl border border-gray-200 bg-gray-50 p-4 space-y-2">
              <div class="text-xs text-gray-500">
                Orders used: <span class="font-medium text-gray-700">{{ campaignPreview.order_count }}</span>
                · Restaurant: <span class="font-medium text-gray-700">{{ campaignPreview.restaurant_name }}</span>
              </div>
              <div class="text-xs text-gray-500" v-if="campaignPreview.top_dishes.length">
                Top dishes: {{ campaignPreview.top_dishes.join(', ') }}
              </div>
              <p class="text-sm text-gray-900 whitespace-pre-wrap">{{ campaignPreview.generated_message }}</p>
            </div>
          </div>

          <div class="bg-white rounded-2xl border border-gray-200 p-5 space-y-4">
            <div>
              <h2 class="text-base font-semibold text-gray-900">Broadcast Campaign (AI from Manager Brief)</h2>
              <p class="text-sm text-gray-500">Manager writes campaign intent; AI creates one SMS for all customers (demo recipient only).</p>
            </div>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <label class="block">
                <span class="block text-xs font-medium text-gray-600 mb-1">Manager Brief</span>
                <textarea
                  v-model="broadcastBrief"
                  rows="3"
                  placeholder="e.g. Hot Chocolate at 25% discount"
                  class="w-full px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200 resize-none"
                />
              </label>
              <div class="text-xs text-gray-500 bg-gray-50 border border-gray-200 rounded-lg px-3 py-2 space-y-1">
                <div><span class="font-medium text-gray-700">Demo recipient:</span> {{ broadcastPreview?.recipients?.join(', ') || '7352075812' }}</div>
                <div><span class="font-medium text-gray-700">Word limit:</span> {{ BROADCAST_MIN_WORDS }}-{{ BROADCAST_MAX_WORDS }} words</div>
                <div><span class="font-medium text-gray-700">Status:</span> Backend API mode</div>
              </div>
            </div>

            <div class="flex items-center gap-2">
              <button
                @click="previewBroadcastCampaign"
                :disabled="broadcastLoading"
                class="px-4 py-2 rounded-lg border border-indigo-200 text-indigo-700 text-sm font-medium hover:bg-indigo-50 disabled:opacity-60"
              >
                {{ broadcastLoading ? 'Generating…' : 'Preview AI Message' }}
              </button>
              <button
                @click="sendBroadcastCampaign"
                :disabled="broadcastSending || !broadcastPreview"
                class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 disabled:opacity-60"
              >
                {{ broadcastSending ? 'Sending…' : 'Send Broadcast SMS' }}
              </button>
            </div>

            <p v-if="broadcastError" class="text-sm text-red-600">{{ broadcastError }}</p>
            <p v-if="broadcastSuccess" class="text-sm text-green-700">{{ broadcastSuccess }}</p>

            <div v-if="broadcastPreview" class="rounded-xl border border-gray-200 bg-gray-50 p-4 space-y-2">
              <div class="text-xs text-gray-500">
                Target recipients: <span class="font-medium text-gray-700">{{ broadcastPreview.recipient_count }}</span>
                · Demo phone: <span class="font-medium text-gray-700">{{ broadcastPreview.recipients.join(', ') }}</span>
              </div>
              <div class="text-xs text-gray-500">
                Word count: <span class="font-medium text-gray-700">{{ countWords(broadcastPreview.generated_message) }}</span>
              </div>
              <p class="text-sm text-gray-900 whitespace-pre-wrap">{{ broadcastPreview.generated_message }}</p>
            </div>
          </div>
        </section>

        <!-- ── STAFF & SHIFTS ─────────────────────────────────────── -->
        <section v-else-if="activeSectionId === 'staff'" class="space-y-0 -mx-6 -my-6">
          <ManagerStaffView />
        </section>

        <!-- ── INVENTORY ──────────────────────────────────────── -->
        <section v-else-if="activeSectionId === 'inventory'" class="space-y-6">
          <ManagerInventoryView :restaurant-id="restaurantId" />
        </section>

        <!-- ── STAFF & SHIFTS ─────────────────────────────────────── -->
        <section v-else-if="activeSectionId === 'staff'" class="space-y-0 -mx-6 -my-6 pt-6 px-6">
          <ManagerStaffView />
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
import ManagerStaffView from '../../components/manager/ManagerStaffView.vue'
import ManagerTableView from '../../components/manager/ManagerTableView.vue'
import ManagerKitchenView from '../../components/manager/ManagerKitchenView.vue'
import ManagerCashierView from '../../components/manager/ManagerCashierView.vue'
import ManagerInventoryView from '../../components/manager/ManagerInventoryView.vue'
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
  { id: 'marketing', label: 'Marketing Campaigns' },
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

// ── Menu state ────────────────────────────────────────────────────────────────
const menuItems   = ref<MenuItem[]>([])
const menuLoading = ref(false)
const menuQuery   = ref('')
const showUnavailable = ref(true)
const semanticResults = ref<MenuItem[]>([])
const semanticLoading = ref(false)
const semanticError = ref('')
let semanticSearchTimer: ReturnType<typeof setTimeout> | null = null

type VegFilterVal = 'all' | 'veg' | 'nonveg'
const vegFilter = ref<VegFilterVal>('all')
const vegFilters = [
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


type SemanticSearchDish = {
  id: string
  name: string
  price: number
  image_base64: string | null
  similarity: number
}

type SemanticSearchResponse = {
  query: string
  results: SemanticSearchDish[]
}

async function runSemanticSearch(query: string) {
  semanticLoading.value = true
  semanticError.value = ''
  try {
    const { data } = await api.get<SemanticSearchResponse>('/ai/semantic/search', {
      params: {
        query,
        restaurant_id: restaurantId.value || undefined,
        limit: 30,
        min_similarity: 0.5,
      },
    })

    const byId = new Map(menuItems.value.map((item) => [item.id, item]))
    semanticResults.value = data.results.map((row) => {
      const existing = byId.get(row.id)
      return {
        id: row.id,
        restaurant_id: existing?.restaurant_id ?? restaurantId.value,
        name: row.name,
        description: existing?.description ?? null,
        price: row.price,
        is_available: existing?.is_available ?? true,
        image_base64: row.image_base64 ?? existing?.image_base64 ?? '',
        is_deleted: existing?.is_deleted ?? false,
        raw_materials: existing?.raw_materials ?? null,
        similarity: row.similarity,
      }
    })
  } catch {
    semanticError.value = 'Semantic search unavailable right now'
    semanticResults.value = []
  } finally {
    semanticLoading.value = false
  }
}

watch(menuQuery, (value) => {
  const query = value.trim()
  if (semanticSearchTimer) clearTimeout(semanticSearchTimer)

  if (query.length < 2) {
    semanticResults.value = []
    semanticError.value = ''
    semanticLoading.value = false
    return
  }

  semanticSearchTimer = setTimeout(() => {
    runSemanticSearch(query)
  }, 350)
})
const summaryCards = computed(() => [
  { label: 'Total Revenue', value: dashStats.value ? '₹' + dashStats.value.total_revenue.toLocaleString('en-IN') : '₹0', helper: 'Last 30 days' },
  { label: 'Total Orders',  value: dashStats.value ? String(dashStats.value.total_orders) : '0', helper: 'Last 30 days' },
  { label: 'Menu Items',    value: String(menuItems.value.length), helper: 'Active dishes' },
  { label: 'Avg Price',     value: menuItems.value.length ? '₹' + (menuItems.value.reduce((s, i) => s + i.price, 0) / menuItems.value.length).toFixed(0) : '₹0', helper: 'Across all items' },
])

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
type ManagerCampaignPreview = {
  phone: string
  restaurant_id: string
  restaurant_name: string
  order_count: number
  top_dishes: string[]
  generated_message: string
  max_chars: number
}

const campaignPhone = ref('7352075812')
const campaignPreview = ref<ManagerCampaignPreview | null>(null)
const campaignLoading = ref(false)
const campaignSending = ref(false)
const campaignError = ref('')
const campaignSuccess = ref('')

type ManagerBroadcastPreview = {
  brief: string
  generated_message: string
  recipients: string[]
  recipient_count: number
  min_words: number
  max_words: number
}

type ManagerBroadcastSendResponse = {
  sent: boolean
  provider: string
  sent_count: number
  recipients: string[]
  generated_message: string
}

const BROADCAST_MIN_WORDS = 10
const BROADCAST_MAX_WORDS = 15

const broadcastBrief = ref('Hot Chocolate at 25% discount')
const broadcastPreview = ref<ManagerBroadcastPreview | null>(null)
const broadcastLoading = ref(false)
const broadcastSending = ref(false)
const broadcastError = ref('')
const broadcastSuccess = ref('')

function normalizeCampaignPhone(raw: string): string {
  const digits = raw.replace(/\D/g, '')
  if (digits.length === 10) return `+91${digits}`
  if (digits.length === 12 && digits.startsWith('91')) return `+${digits}`
  if (raw.trim().startsWith('+')) return raw.trim()
  return raw.trim()
}

async function previewCampaign() {
  campaignError.value = ''
  campaignSuccess.value = ''
  campaignLoading.value = true
  try {
    const phone = normalizeCampaignPhone(campaignPhone.value)
    const { data } = await api.post<ManagerCampaignPreview>('/manager/marketing/preview', {
      phone,
    })
    campaignPreview.value = data
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } } }
    campaignError.value = err?.response?.data?.detail ?? 'Failed to generate campaign message.'
    campaignPreview.value = null
  } finally {
    campaignLoading.value = false
  }
}

async function sendCampaign() {
  campaignError.value = ''
  campaignSuccess.value = ''
  campaignSending.value = true
  try {
    const phone = normalizeCampaignPhone(campaignPhone.value)
    const { data } = await api.post('/manager/marketing/send', {
      phone,
    })
    campaignSuccess.value = `Message sent successfully via ${data.provider}.`
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } } }
    campaignError.value = err?.response?.data?.detail ?? 'Failed to send campaign SMS.'
  } finally {
    campaignSending.value = false
  }
}

function countWords(message: string): number {
  const normalized = message.replace(/\s+/g, ' ').trim()
  if (!normalized) return 0
  return normalized.split(' ').length
}

async function previewBroadcastCampaign() {
  broadcastError.value = ''
  broadcastSuccess.value = ''

  const brief = broadcastBrief.value.trim()
  if (!brief) {
    broadcastPreview.value = null
    broadcastError.value = 'Please enter a campaign brief before generating a message.'
    return
  }

  broadcastLoading.value = true
  try {
    const { data } = await api.post<ManagerBroadcastPreview>('/manager/marketing/broadcast/preview', {
      brief,
    })
    broadcastPreview.value = data
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } } }
    broadcastPreview.value = null
    broadcastError.value = err?.response?.data?.detail ?? 'Failed to generate broadcast message preview.'
  } finally {
    broadcastLoading.value = false
  }
}

async function sendBroadcastCampaign() {
  broadcastError.value = ''
  broadcastSuccess.value = ''

  if (!broadcastPreview.value) {
    broadcastError.value = 'Generate a preview before sending.'
    return
  }

  broadcastSending.value = true
  try {
    const brief = broadcastPreview.value.brief || broadcastBrief.value.trim()
    const { data } = await api.post<ManagerBroadcastSendResponse>('/manager/marketing/broadcast/send', {
      brief,
    })
    broadcastSuccess.value = `Broadcast sent to ${data.sent_count} recipient(s) via ${data.provider}.`
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } } }
    broadcastError.value = err?.response?.data?.detail ?? 'Failed to send broadcast SMS.'
  } finally {
    broadcastSending.value = false
  }
}
onMounted(() => { loadMenu(); loadDashboard() })
</script>