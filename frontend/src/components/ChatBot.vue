<template>
    <!-- Floating button -->
    <Teleport to="body">
      <div class="fixed bottom-6 right-6 z-50 flex flex-col items-end gap-3">
  
        <!-- Chat panel -->
        <Transition
          enter-active-class="transition duration-300 ease-out"
          enter-from-class="opacity-0 translate-y-4 scale-95"
          enter-to-class="opacity-100 translate-y-0 scale-100"
          leave-active-class="transition duration-200 ease-in"
          leave-from-class="opacity-100 translate-y-0 scale-100"
          leave-to-class="opacity-0 translate-y-4 scale-95"
        >
          <div v-if="isOpen"
            class="w-[370px] max-h-[600px] bg-white rounded-3xl shadow-2xl border border-gray-100 flex flex-col overflow-hidden"
            style="box-shadow: 0 25px 60px rgba(99,102,241,0.18), 0 4px 20px rgba(0,0,0,0.08)">
  
            <!-- Header -->
            <div class="relative bg-gradient-to-r from-indigo-600 to-violet-600 px-5 py-4 flex items-center gap-3">
              <!-- Animated avatar -->
              <div class="relative shrink-0">
                <div class="w-10 h-10 rounded-2xl bg-white/20 backdrop-blur flex items-center justify-center text-xl">
                  🤖
                </div>
                <span class="absolute -bottom-0.5 -right-0.5 w-3.5 h-3.5 bg-emerald-400 rounded-full border-2 border-indigo-600"></span>
              </div>
              <div class="flex-1 min-w-0">
                <div class="text-white font-semibold text-sm">RestroBot</div>
                <div class="text-indigo-200 text-xs">
                  {{ isLoading ? 'Typing…' : 'Online · Ready to help' }}
                </div>
              </div>
              <div class="flex items-center gap-1.5">
                <button @click="clearChat"
                  class="w-8 h-8 rounded-xl bg-white/10 hover:bg-white/20 transition flex items-center justify-center text-white/80 hover:text-white"
                  title="Clear chat">
                  <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/>
                  </svg>
                </button>
                <button @click="closeChat"
                  class="w-8 h-8 rounded-xl bg-white/10 hover:bg-white/20 transition flex items-center justify-center text-white/80 hover:text-white">
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2.5" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12"/>
                  </svg>
                </button>
              </div>
            </div>
  
            <!-- Messages -->
            <div ref="messagesEl"
              class="flex-1 overflow-y-auto px-4 py-4 space-y-3 scroll-smooth"
              style="min-height: 300px; max-height: 420px; background: linear-gradient(180deg, #f8f9ff 0%, #ffffff 100%)">
  
              <!-- Welcome message -->
              <div v-if="messages.length === 0" class="flex flex-col items-center justify-center h-full py-8 text-center space-y-3">
                <div class="text-5xl">👋</div>
                <div class="text-gray-800 font-semibold">Hi! I'm RestroBot</div>
                <div class="text-gray-500 text-sm max-w-[240px]">Ask me about the menu, orders, or anything about RestroOps!</div>
                <!-- Quick prompts -->
                <div class="flex flex-wrap justify-center gap-2 mt-2">
                  <button v-for="prompt in quickPrompts" :key="prompt"
                    @click="sendMessage(prompt)"
                    class="px-3 py-1.5 rounded-full border border-indigo-200 bg-indigo-50 text-indigo-700 text-xs font-medium hover:bg-indigo-100 transition">
                    {{ prompt }}
                  </button>
                </div>
              </div>
  
              <!-- Chat messages -->
              <template v-else>
                <div v-for="msg in messages" :key="msg.id"
                  class="flex gap-2.5"
                  :class="msg.role === 'user' ? 'flex-row-reverse' : 'flex-row'">
  
                  <!-- Avatar -->
                  <div class="shrink-0 mt-0.5">
                    <div v-if="msg.role === 'assistant'"
                      class="w-7 h-7 rounded-xl bg-gradient-to-br from-indigo-500 to-violet-600 flex items-center justify-center text-sm">
                      🤖
                    </div>
                    <div v-else
                      class="w-7 h-7 rounded-xl bg-gray-200 flex items-center justify-center text-xs font-bold text-gray-600">
                      {{ userInitial }}
                    </div>
                  </div>
  
                  <!-- Bubble -->
                  <div class="max-w-[78%] space-y-0.5">
                    <div class="px-3.5 py-2.5 rounded-2xl text-sm leading-relaxed"
                      :class="msg.role === 'user'
                        ? 'bg-gradient-to-br from-indigo-600 to-violet-600 text-white rounded-tr-sm'
                        : 'bg-white text-gray-800 border border-gray-100 shadow-sm rounded-tl-sm'">
                      <!-- Render markdown-like content -->
                      <span v-html="renderContent(msg.content)"></span>
                      <!-- Streaming cursor -->
                      <span v-if="msg.streaming && msg.content"
                        class="inline-block w-1.5 h-4 bg-indigo-400 rounded-sm ml-0.5 animate-pulse align-middle"></span>
                      <!-- Typing dots if empty + streaming -->
                      <span v-if="msg.streaming && !msg.content" class="flex items-center gap-1 py-0.5">
                        <span class="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce" style="animation-delay:0ms"></span>
                        <span class="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce" style="animation-delay:150ms"></span>
                        <span class="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce" style="animation-delay:300ms"></span>
                      </span>
                    </div>
                    <div class="text-[10px] text-gray-400 px-1"
                      :class="msg.role === 'user' ? 'text-right' : 'text-left'">
                      {{ fmtTime(msg.timestamp) }}
                    </div>
                  </div>
                </div>
              </template>
            </div>
  
            <!-- Input -->
            <div class="px-4 pb-4 pt-3 border-t border-gray-100 bg-white">
              <div class="flex items-end gap-2 bg-gray-50 rounded-2xl border border-gray-200 px-3 py-2 focus-within:border-indigo-300 focus-within:ring-2 focus-within:ring-indigo-100 transition">
                <textarea
                  ref="inputEl"
                  v-model="input"
                  rows="1"
                  placeholder="Ask me anything…"
                  class="flex-1 bg-transparent text-sm text-gray-800 placeholder-gray-400 resize-none outline-none max-h-24 leading-relaxed py-0.5"
                  @keydown.enter.exact.prevent="submit"
                  @input="autoResize"
                />
                <button @click="submit" :disabled="!input.trim() || isLoading"
                  class="shrink-0 w-8 h-8 rounded-xl flex items-center justify-center transition"
                  :class="input.trim() && !isLoading
                    ? 'bg-gradient-to-br from-indigo-600 to-violet-600 text-white hover:opacity-90 shadow-sm'
                    : 'bg-gray-200 text-gray-400 cursor-not-allowed'">
                  <svg v-if="!isLoading" class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2.5" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" d="M6 12L3.269 3.126A59.768 59.768 0 0121.485 12 59.77 59.77 0 013.269 20.876L5.999 12zm0 0h7.5"/>
                  </svg>
                  <svg v-else class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/>
                  </svg>
                </button>
              </div>
              <div class="text-center text-[10px] text-gray-400 mt-1.5">Enter to send · Shift+Enter for new line</div>
            </div>
  
          </div>
        </Transition>
  
        <!-- FAB button -->
        <button @click="toggleChat"
          class="relative w-14 h-14 rounded-2xl flex items-center justify-center shadow-lg transition-all duration-300 hover:scale-110 active:scale-95"
          :class="isOpen
            ? 'bg-gradient-to-br from-gray-700 to-gray-900'
            : 'bg-gradient-to-br from-indigo-600 to-violet-600'"
          style="box-shadow: 0 8px 30px rgba(99,102,241,0.4)">
  
          <!-- Unread dot -->
          <span v-if="!isOpen && messages.length > 0"
            class="absolute -top-1 -right-1 w-5 h-5 bg-emerald-500 rounded-full border-2 border-white flex items-center justify-center text-white text-[9px] font-bold">
            {{ messages.filter(m => m.role === 'assistant').length }}
          </span>
  
          <Transition
            enter-active-class="transition duration-200"
            enter-from-class="opacity-0 rotate-90 scale-50"
            enter-to-class="opacity-100 rotate-0 scale-100"
            leave-active-class="transition duration-150"
            leave-from-class="opacity-100 rotate-0 scale-100"
            leave-to-class="opacity-0 -rotate-90 scale-50"
            mode="out-in">
            <svg v-if="isOpen" key="close" class="w-6 h-6 text-white" fill="none" stroke="currentColor" stroke-width="2.5" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12"/>
            </svg>
            <span v-else key="bot" class="text-2xl">🤖</span>
          </Transition>
        </button>
  
      </div>
    </Teleport>
  </template>
  
  <script setup lang="ts">
  import { ref, watch, nextTick, computed } from 'vue'
  import { useChat } from '../composables/useChat'
  import { useAuthStore } from '../stores/auth'
  
  const { messages, isOpen, isLoading, toggleChat, closeChat, clearChat, sendMessage } = useChat()
  const auth = useAuthStore()
  
  const input      = ref('')
  const messagesEl = ref<HTMLDivElement | null>(null)
  const inputEl    = ref<HTMLTextAreaElement | null>(null)
  
  const userInitial = computed(() => (auth.name ?? 'U').charAt(0).toUpperCase())
  
  const quickPrompts = [
    "What's on the menu?",
    "Most popular dishes?",
    "How to place an order?",
    "Today's specials?",
  ]
  
  function submit() {
    if (!input.value.trim() || isLoading.value) return
    sendMessage(input.value)
    input.value = ''
    if (inputEl.value) {
      inputEl.value.style.height = 'auto'
    }
  }
  
  function autoResize(e: Event) {
    const el = e.target as HTMLTextAreaElement
    el.style.height = 'auto'
    el.style.height = Math.min(el.scrollHeight, 96) + 'px'
  }
  
  function fmtTime(d: Date) {
    return d.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' })
  }
  
  // Basic markdown-like rendering
  function renderContent(text: string): string {
    return text
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
      .replace(/\*(.+?)\*/g, '<em>$1</em>')
      .replace(/`(.+?)`/g, '<code class="bg-gray-100 text-indigo-700 px-1 rounded text-xs">$1</code>')
      .replace(/^• (.+)$/gm, '<li class="ml-3 list-disc">$1</li>')
      .replace(/^- (.+)$/gm, '<li class="ml-3 list-disc">$1</li>')
      .replace(/\n/g, '<br/>')
  }
  
  // Auto-scroll to bottom when new messages arrive
  watch(messages, async () => {
    await nextTick()
    if (messagesEl.value) {
      messagesEl.value.scrollTop = messagesEl.value.scrollHeight
    }
  }, { deep: true })
  
  // Focus input when chat opens
  watch(isOpen, async (open) => {
    if (open) {
      await nextTick()
      inputEl.value?.focus()
    }
  })
  </script>