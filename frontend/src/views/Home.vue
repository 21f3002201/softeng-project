<template>
  <div class="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-purple-50 text-gray-800">
    
    <!-- Navbar -->
    <nav class="flex items-center justify-between px-8 py-5 max-w-7xl mx-auto">
      <div class="flex items-center space-x-2">
        <div class="w-10 h-10 rounded-lg bg-indigo-600 flex items-center justify-center text-white font-bold">
          R
        </div>
        <span class="text-xl font-semibold">RestroOps</span>
      </div>

      <div class="hidden md:flex space-x-8 text-sm font-medium">
        <a href="#" class="hover:text-indigo-600 transition">Features</a>
        <a href="#" class="hover:text-indigo-600 transition">Pricing</a>
        <a href="#" class="hover:text-indigo-600 transition">About</a>
      </div>

      <button class="bg-indigo-600 text-white px-5 py-2 rounded-lg shadow-md hover:bg-indigo-700 transition"
        type="button"
        @click="router.push('/login')">
        Login
      </button>
    </nav>

    <!-- Hero Section -->
    <section class="text-center px-6 py-24 max-w-4xl mx-auto">
      <span class="inline-block px-4 py-1 text-sm bg-indigo-100 text-indigo-600 rounded-full mb-6">
        AI-Powered Restaurant Management
      </span>

      <h1 class="text-4xl md:text-6xl font-extrabold leading-tight mb-6">
        The Operating System for
        <span class="text-indigo-600">Modern Restaurants</span>
      </h1>

      <p class="text-lg text-gray-600 mb-10">
        Streamline operations, reduce waste, and increase margins with one unified platform.
        From inventory to analytics — everything in one place.
      </p>

      <div class="flex justify-center space-x-4">
        <button class="bg-indigo-600 text-white px-8 py-3 rounded-xl shadow-lg hover:bg-indigo-700 transition">
          Get Started
        </button>

        <button class="border border-gray-300 px-8 py-3 rounded-xl hover:bg-gray-100 transition">
          Book Demo
        </button>
      </div>
    </section>

    <!-- Features Section -->
    <section class="px-8 pb-24 max-w-6xl mx-auto">
      <div class="grid md:grid-cols-3 gap-8">
        
        <div class="bg-white p-8 rounded-2xl shadow-sm hover:shadow-md transition">
          <h3 class="text-xl font-semibold mb-3">Real-Time Analytics</h3>
          <p class="text-gray-600">
            Track revenue, margins, and trends live with intelligent dashboards.
          </p>
        </div>

        <div class="bg-white p-8 rounded-2xl shadow-sm hover:shadow-md transition">
          <h3 class="text-xl font-semibold mb-3">Smart Inventory</h3>
          <p class="text-gray-600">
            Reduce waste and prevent stockouts with AI-driven predictions.
          </p>
        </div>

        <div class="bg-white p-8 rounded-2xl shadow-sm hover:shadow-md transition">
          <h3 class="text-xl font-semibold mb-3">Kitchen Efficiency</h3>
          <p class="text-gray-600">
            Optimize ticket times and improve order coordination.
          </p>
        </div>

      </div>
    </section>

    <!-- Footer -->
    <footer class="text-center py-8 text-sm text-gray-500 border-t">
      © 2026 RestroOps. All rights reserved.
    </footer>

  </div>
</template>

<script setup lang="ts">
import { useRouter } from "vue-router"

const router = useRouter()
</script>