<template>
  <RouterView />
  <!-- Global chatbot — visible on all authenticated dashboards -->
  <ChatBot v-if="auth.isLoggedIn" />
</template>

<script setup lang="ts">
import { RouterView } from 'vue-router'
import ChatBot from './components/ChatBot.vue'
import { useAuthStore } from './stores/auth'

const auth = useAuthStore()
</script>