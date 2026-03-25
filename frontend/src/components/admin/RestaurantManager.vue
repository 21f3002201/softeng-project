<template>
  <section class="bg-white rounded-2xl border border-gray-200 p-5 space-y-4">

    <h2 class="text-lg font-semibold">Restaurants</h2>

    <!-- Add Restaurant -->
    <div class="flex gap-2">
      <input
        v-model="newRestaurant"
        placeholder="Enter restaurant name"
        class="border px-3 py-2 rounded w-full"
      />
      <button @click="addRestaurant" class="bg-indigo-600 text-white px-4 py-2 rounded">
        Add
      </button>
    </div>

    <!-- List -->
    <ul class="space-y-2">
      <li
        v-for="restaurant in restaurants"
        :key="restaurant.id"
        class="flex justify-between items-center border p-3 rounded"
      >
        <div v-if="editId !== restaurant.id">
          {{ restaurant.name }}
        </div>

        <!-- Edit Mode -->
        <input
          v-else
          v-model="editName"
          class="border px-2 py-1 rounded"
        />

        <div class="flex gap-2">
          <button
            v-if="editId !== restaurant.id"
            @click="startEdit(restaurant)"
            class="text-blue-600"
          >
            Edit
          </button>

          <button
            v-if="editId === restaurant.id"
            @click="updateRestaurant(restaurant.id)"
            class="text-green-600"
          >
            Save
          </button>

          <button
            @click="deleteRestaurant(restaurant.id)"
            class="text-red-600"
          >
            Delete
          </button>
        </div>
      </li>
    </ul>

  </section>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import axios from 'axios'

// Replace with your backend URL
const API = 'http://localhost:8000/restaurants'

// State
const restaurants = ref<any[]>([])
const newRestaurant = ref('')
const editId = ref<string | null>(null)
const editName = ref('')

// --------------------
// API CALLS
// --------------------

// Fetch
async function fetchRestaurants() {
  const res = await axios.get(API)
  restaurants.value = res.data
}

// Create
async function addRestaurant() {
  if (!newRestaurant.value) return

  const res = await axios.post(API, {
    name: newRestaurant.value
  })

  restaurants.value.push(res.data)
  newRestaurant.value = ''
}

// Delete
async function deleteRestaurant(id: string) {
  await axios.delete(`${API}/${id}`)
  restaurants.value = restaurants.value.filter(r => r.id !== id)
}

// Edit start
function startEdit(restaurant: any) {
  editId.value = restaurant.id
  editName.value = restaurant.name
}

// Update
async function updateRestaurant(id: string) {
  const res = await axios.put(`${API}/${id}`, {
    name: editName.value
  })

  const index = restaurants.value.findIndex(r => r.id === id)
  restaurants.value[index] = res.data

  editId.value = null
}

// Initial load
fetchRestaurants()
</script>