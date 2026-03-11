<template>
  <div class="mb-6">

    <div class="flex flex-wrap gap-3">

      <button
        v-for="category in categories"
        :key="category.id"
        @click="selectCategory(category)"
        :class="[
          'px-4 py-2 rounded-full text-sm font-medium transition',
          selectedCategory === category.name
            ? 'bg-indigo-600 text-white shadow'
            : 'bg-white border hover:border-indigo-400'
        ]"
      >
        {{ category.name }}
      </button>

    </div>

  </div>
</template>

<script setup>
import { ref } from "vue"

const emit = defineEmits(["categorySelected"])

const categories = [
  { id: 1, name: "Starters" },
  { id: 2, name: "Main Course" },
  { id: 3, name: "Tandoori" },
  { id: 4, name: "Bread/Roti" },
  { id: 5, name: "Mocktails" },
  { id: 6, name: "Desserts" }
]

const selectedCategory = ref(categories[0].name)

function selectCategory(category) {
  selectedCategory.value = category.name
  emit("categorySelected", category.name)
}
</script>