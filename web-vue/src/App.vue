<script setup>
import { ref, nextTick } from 'vue'

const message = ref('')
const language = ref('auto')
const messages = ref([]) // { role: 'user' | 'assistant', text: string, status?: string }
const loading = ref(false)
const error = ref('')
const chatBody = ref(null)
const copiedIndex = ref(null)

const quickPrompts = [
  {
    label: 'Mensagem p/ recrutador',
    text: 'Escreva uma mensagem curta e natural para enviar no LinkedIn para o recrutador desta vaga:\n',
  },
  {
    label: 'Analisar aderência',
    text: 'Analise minha aderência, keywords ATS que faltam e o que destacar para esta vaga:\n',
  },
  {
    label: 'Adaptar resumo',
    text: 'Sugira como adaptar meu resumo do currículo/LinkedIn (sem inventar experiência) para:\n',
  },
]

function applyPrompt(text) {
  message.value = text
}

async function scrollToBottom() {
  await nextTick()
  if (chatBody.value) {
    chatBody.value.scrollTop = chatBody.value.scrollHeight
  }
}

async function copyText(text, index) {
  try {
    await navigator.clipboard.writeText(text)
    copiedIndex.value = index
    setTimeout(() => {
      copiedIndex.value = null
    }, 1500)
  } catch {
    // fallback silencioso
  }
}

async function sendMessage() {
  const content = message.value.trim()
  if (!content || loading.value) return

  loading.value = true
  error.value = ''
  message.value = ''

  messages.value.push({ role: 'user', text: content })
  const assistantIndex = messages.value.push({
    role: 'assistant',
    text: '',
    status: 'Conectando...',
  }) - 1

  await scrollToBottom()

  try {
    const res = await fetch('http://localhost:8080/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message: content,
        language: language.value,
      }),
    })

    if (!res.ok) {
      throw new Error(`HTTP ${res.status}`)
    }

    const reader = res.body.getReader()
    const decoder = new TextDecoder('utf-8')
    let buffer = ''

    while (true) {
      const { value, done } = await reader.read()
      if (done) break

      buffer += decoder.decode(value, { stream: true })
      const blocks = buffer.split('\n\n')
      buffer = blocks.pop() || ''

      for (const block of blocks) {
        const lines = block.split('\n')
        const eventLine = lines.find((l) => l.startsWith('event:'))
        const dataLine = lines.find((l) => l.startsWith('data:'))
        if (!eventLine || !dataLine) continue

        const event = eventLine.replace('event:', '').trim()
        const data = JSON.parse(dataLine.replace('data:', '').trim())

        if (event === 'tool') {
          messages.value[assistantIndex].status =
            data.status === 'running'
              ? `Consultando ${data.name}...`
              : ''
        } else if (event === 'token') {
          messages.value[assistantIndex].status = ''
          messages.value[assistantIndex].text += data.text
          await scrollToBottom()
        } else if (event === 'error') {
          error.value = data.message || 'Erro no agente'
        } else if (event === 'done') {
          messages.value[assistantIndex].status = ''
        }
      }
    }
  } catch (err) {
    error.value = err.message || 'Falha ao conectar no gateway Go (:8080)'
    messages.value[assistantIndex].status = ''
  } finally {
    loading.value = false
  }
}

function handleKeydown(e) {
  if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
    sendMessage()
  }
}

function clearChat() {
  messages.value = []
  error.value = ''
}
</script>

<template>
  <div class="page">
    <div class="widget">
      <header class="header">
        <div class="brand">
          <span class="dot"></span>
          <div>
            <h2>Job Copilot</h2>
            <span class="subtitle">Widget rápido · Vue 3</span>
          </div>
        </div>

        <div class="header-actions">
          <select v-model="language" class="select" aria-label="Idioma">
            <option value="auto">Auto</option>
            <option value="pt">PT-BR</option>
            <option value="en">EN</option>
          </select>
          <button
            v-if="messages.length"
            class="icon-btn"
            @click="clearChat"
            title="Limpar conversa"
          >
            Limpar
          </button>
        </div>
      </header>

      <div class="chat-body" ref="chatBody">
        <div v-if="!messages.length" class="empty-state">
          <p>Cole um trecho de vaga do LinkedIn ou Gupy, ou escolha um atalho:</p>
          <div class="chips">
            <button
              v-for="p in quickPrompts"
              :key="p.label"
              class="chip"
              @click="applyPrompt(p.text)"
            >
              {{ p.label }}
            </button>
          </div>
        </div>

        <div
          v-for="(msg, i) in messages"
          :key="i"
          :class="['bubble-row', msg.role]"
        >
          <div class="bubble">
            <span v-if="msg.status" class="status">{{ msg.status }}</span>
            <pre class="text">{{ msg.text }}</pre>
            <button
              v-if="msg.role === 'assistant' && msg.text"
              class="copy-btn"
              @click="copyText(msg.text, i)"
            >
              {{ copiedIndex === i ? 'Copiado!' : 'Copiar' }}
            </button>
          </div>
        </div>
      </div>

      <p v-if="error" class="error">{{ error }}</p>

      <footer class="composer">
        <textarea
          v-model="message"
          rows="3"
          placeholder="Cole a vaga ou faça uma pergunta... (Ctrl+Enter para enviar)"
          @keydown="handleKeydown"
        ></textarea>
        <div class="composer-actions">
          <span class="hint">Ctrl + Enter</span>
          <button class="send-btn" @click="sendMessage" :disabled="loading || !message.trim()">
            {{ loading ? 'Gerando...' : 'Enviar' }}
          </button>
        </div>
      </footer>
    </div>
  </div>
</template>

<style scoped>
.page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1.5rem;
  background: #0f172a;
  font-family: system-ui, -apple-system, sans-serif;
  box-sizing: border-box;
}

.widget {
  width: 100%;
  max-width: 640px;
  height: 78vh;
  max-height: 760px;
  background: #1e293b;
  border: 1px solid #334155;
  border-radius: 16px;
  box-shadow: 0 20px 45px rgba(0, 0, 0, 0.35);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  color: #f1f5f9;
}

.header {
  padding: 1rem 1.25rem;
  border-bottom: 1px solid #334155;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
  background: #1e293b;
}

.brand {
  display: flex;
  align-items: center;
  gap: 0.7rem;
}

.dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #22c55e;
  box-shadow: 0 0 8px rgba(34, 197, 94, 0.6);
}

.brand h2 {
  margin: 0;
  font-size: 1rem;
  font-weight: 600;
}

.subtitle {
  font-size: 0.75rem;
  color: #94a3b8;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.select {
  background: #0f172a;
  color: #f1f5f9;
  border: 1px solid #475569;
  border-radius: 8px;
  padding: 0.35rem 0.6rem;
  font-size: 0.85rem;
  cursor: pointer;
}

.icon-btn {
  background: transparent;
  color: #94a3b8;
  border: 1px solid #475569;
  border-radius: 8px;
  padding: 0.35rem 0.65rem;
  font-size: 0.8rem;
  cursor: pointer;
}

.icon-btn:hover {
  color: #f1f5f9;
  border-color: #64748b;
}

.chat-body {
  flex: 1;
  padding: 1.25rem;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 0.9rem;
}

.empty-state {
  margin: auto 0;
  text-align: center;
  color: #94a3b8;
  font-size: 0.92rem;
}

.chips {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 0.5rem;
  margin-top: 0.9rem;
}

.chip {
  background: #0f172a;
  color: #e2e8f0;
  border: 1px solid #334155;
  border-radius: 999px;
  padding: 0.45rem 0.85rem;
  font-size: 0.82rem;
  cursor: pointer;
  transition: border-color 0.15s, background 0.15s;
}

.chip:hover {
  border-color: #3b82f6;
  background: #172554;
}

.bubble-row {
  display: flex;
}

.bubble-row.user {
  justify-content: flex-end;
}

.bubble-row.assistant {
  justify-content: flex-start;
}

.bubble {
  max-width: 85%;
  padding: 0.75rem 0.95rem;
  border-radius: 12px;
  position: relative;
}

.bubble-row.user .bubble {
  background: #2563eb;
  color: #ffffff;
  border-bottom-right-radius: 4px;
}

.bubble-row.assistant .bubble {
  background: #0f172a;
  border: 1px solid #334155;
  color: #e2e8f0;
  border-bottom-left-radius: 4px;
}

.text {
  margin: 0;
  white-space: pre-wrap;
  word-wrap: break-word;
  font-family: inherit;
  font-size: 0.9rem;
  line-height: 1.5;
}

.status {
  display: block;
  font-size: 0.78rem;
  color: #60a5fa;
  margin-bottom: 0.35rem;
}

.copy-btn {
  margin-top: 0.5rem;
  background: transparent;
  border: 1px solid #334155;
  color: #94a3b8;
  border-radius: 6px;
  padding: 0.2rem 0.5rem;
  font-size: 0.72rem;
  cursor: pointer;
}

.copy-btn:hover {
  color: #f1f5f9;
  border-color: #64748b;
}

.error {
  margin: 0;
  padding: 0.5rem 1.25rem;
  font-size: 0.82rem;
  color: #fca5a5;
  background: rgba(220, 38, 38, 0.15);
  border-top: 1px solid rgba(220, 38, 38, 0.3);
}

.composer {
  padding: 0.9rem 1.25rem 1rem;
  border-top: 1px solid #334155;
  background: #1e293b;
  display: flex;
  flex-direction: column;
  gap: 0.55rem;
}

textarea {
  width: 100%;
  box-sizing: border-box;
  background: #0f172a;
  color: #f1f5f9;
  border: 1px solid #334155;
  border-radius: 10px;
  padding: 0.7rem 0.85rem;
  font-family: inherit;
  font-size: 0.9rem;
  resize: none;
  outline: none;
}

textarea:focus {
  border-color: #3b82f6;
}

.composer-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.hint {
  font-size: 0.75rem;
  color: #64748b;
}

.send-btn {
  background: #2563eb;
  color: #ffffff;
  border: none;
  border-radius: 8px;
  padding: 0.55rem 1.25rem;
  font-weight: 600;
  font-size: 0.88rem;
  cursor: pointer;
  transition: background 0.15s;
}

.send-btn:hover:not(:disabled) {
  background: #1d4ed8;
}

.send-btn:disabled {
  background: #475569;
  cursor: not-allowed;
}
</style>