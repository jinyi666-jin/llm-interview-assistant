import { defineStore } from 'pinia'
import { ref } from 'vue'
import { newChat, getChatHistory, clearChat, getFiles, deleteFile, clearKnowledge, getSessions } from '../api/index.js'

export const useAppStore = defineStore('app', () => {
  const sessionId = ref('')
  const messages = ref([])
  const files = ref([])
  const sessions = ref([])
  const isProcessing = ref(false)
  const isCompiling = ref(false)
  const compileProgress = ref({ current: 0, total: 0, message: '' })

  async function initSession() {
    try {
      const res = await newChat()
      sessionId.value = res.data.data.session_id
    } catch {
      sessionId.value = 'session_' + Date.now()
    }
  }

  async function loadHistory() {
    if (!sessionId.value) return
    try {
      const res = await getChatHistory(sessionId.value)
      if (res.data.code === 200) {
        messages.value = res.data.data.map((m) => ({
          role: m.role,
          content: m.content,
          sources: [],
          mode: 'qa',
        }))
      }
    } catch {
      // 忽略加载历史失败
    }
  }

  async function loadSessions() {
    try {
      const res = await getSessions()
      if (res.data.code === 200) {
        sessions.value = res.data.data
      }
    } catch {
      // 忽略加载失败
    }
  }

  async function switchSession(sessionIdStr) {
    sessionId.value = sessionIdStr
    messages.value = []
    await loadHistory()
  }

  function addMessage(message) {
    messages.value.push(message)
  }

  function updateLastMessage(content) {
    if (messages.value.length > 0) {
      messages.value[messages.value.length - 1].content += content
    }
  }

  function setLastMessageSources(sources, mode) {
    if (messages.value.length > 0) {
      messages.value[messages.value.length - 1].sources = sources
      messages.value[messages.value.length - 1].mode = mode
    }
  }

  async function clearCurrentChat() {
    if (sessionId.value) {
      await clearChat(sessionId.value)
    }
    messages.value = []
  }

  async function newSession() {
    await clearCurrentChat()
    await initSession()
  }

  async function loadFiles() {
    try {
      const res = await getFiles()
      if (res.data.code === 200) {
        files.value = res.data.data
      }
    } catch {
      // 忽略
    }
  }

  async function removeFile(fileId) {
    await deleteFile(fileId)
    await loadFiles()
  }

  async function clearAllKnowledge() {
    await clearKnowledge()
    await loadFiles()
  }

  return {
    sessionId,
    messages,
    files,
    sessions,
    isProcessing,
    isCompiling,
    compileProgress,
    initSession,
    loadSessions,
    switchSession,
    loadHistory,
    addMessage,
    updateLastMessage,
    setLastMessageSources,
    clearCurrentChat,
    newSession,
    loadFiles,
    removeFile,
    clearAllKnowledge,
  }
})