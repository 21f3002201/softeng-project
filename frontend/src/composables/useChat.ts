import { ref, readonly } from 'vue'
import { api } from './useApi'

export type ChatRole = 'user' | 'assistant'

export interface ChatMessage {
  id: string
  role: ChatRole
  content: string
  timestamp: Date
  streaming?: boolean
}

const messages    = ref<ChatMessage[]>([])
const isOpen      = ref(false)
const isLoading   = ref(false)
const streamingId = ref<string | null>(null)

function toggleChat()  { isOpen.value = !isOpen.value }
function openChat()    { isOpen.value = true }
function closeChat()   { isOpen.value = false }
function clearChat()   { messages.value = [] }

function mkId() { return Math.random().toString(36).slice(2) }

async function sendMessage(content: string) {
  if (!content.trim() || isLoading.value) return

  // Add user message
  messages.value.push({
    id: mkId(), role: 'user', content: content.trim(), timestamp: new Date(),
  })

  isLoading.value = true

  // Add empty assistant message for streaming
  const assistantId = mkId()
  streamingId.value = assistantId
  messages.value.push({
    id: assistantId, role: 'assistant', content: '', timestamp: new Date(), streaming: true,
  })

  const history = messages.value
    .filter((m) => !m.streaming || m.id !== assistantId)
    .slice(-12)
    .map((m) => ({ role: m.role, content: m.content }))

  try {
    // Try streaming first
    const response = await fetch(`${import.meta.env.VITE_API_URL ?? 'http://localhost:8000'}/chat/stream`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify({ messages: history }),
    })

    if (!response.ok || !response.body) throw new Error('Stream failed')

    const reader  = response.body.getReader()
    const decoder = new TextDecoder()
    let   buffer  = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break

      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() ?? ''

      for (const line of lines) {
        if (!line.startsWith('data: ')) continue
        const payload = line.slice(6).trim()
        if (payload === '[DONE]') break

        try {
          const parsed = JSON.parse(payload)
          if (parsed.error) {
            updateAssistant(assistantId, `⚠️ ${parsed.error}`)
          } else if (parsed.token) {
            appendToAssistant(assistantId, parsed.token)
          }
        } catch { /* skip malformed chunk */ }
      }
    }
  } catch {
    // Fallback to non-streaming
    try {
      const { data } = await api.post<{ reply: string }>('/chat/message', {
        messages: history,
      })
      updateAssistant(assistantId, data.reply)
    } catch (e: unknown) {
      const err = e as { response?: { data?: { detail?: string } } }
      updateAssistant(assistantId, `⚠️ ${err?.response?.data?.detail ?? 'Something went wrong. Please try again.'}`)
    }
  } finally {
    // Mark streaming done
    const msg = messages.value.find((m) => m.id === assistantId)
    if (msg) msg.streaming = false
    streamingId.value = null
    isLoading.value   = false
  }
}

function appendToAssistant(id: string, token: string) {
  const msg = messages.value.find((m) => m.id === id)
  if (msg) msg.content += token
}

function updateAssistant(id: string, content: string) {
  const msg = messages.value.find((m) => m.id === id)
  if (msg) msg.content = content
}

// Singleton export
export function useChat() {
  return {
    messages:    readonly(messages),
    isOpen:      readonly(isOpen),
    isLoading:   readonly(isLoading),
    streamingId: readonly(streamingId),
    toggleChat,
    openChat,
    closeChat,
    clearChat,
    sendMessage,
  }
}