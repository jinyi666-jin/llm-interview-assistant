<template>
  <div class="message-input-area">
    <div class="input-wrapper">
      <el-input
        v-model="inputText"
        type="textarea"
        :rows="2"
        placeholder="输入您的问题，按 Enter 发送（Shift+Enter 换行）..."
        :disabled="store.isProcessing"
        resize="none"
        @keydown.enter.exact="handleSend"
      />
      <el-button
        type="primary"
        :disabled="!inputText.trim() || store.isProcessing"
        @click="handleSend"
        class="send-btn"
      >
        <el-icon :size="20"><Promotion /></el-icon>
      </el-button>
    </div>

    <div v-if="store.isCompiling" class="compile-status">
      <el-progress
        :percentage="compilePercent"
        :text-inside="true"
        :stroke-width="20"
        :status="compilePercent === 100 ? 'success' : undefined"
      />
      <span class="compile-text">{{ store.compileProgress.message }}</span>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { useAppStore } from '../store/index.js'

const store = useAppStore()
const inputText = ref('')

const compilePercent = computed(() => {
  const { current, total } = store.compileProgress
  if (total === 0) return 0
  return Math.round((current / total) * 100)
})

function handleSend() {
  const text = inputText.value.trim()
  if (!text || store.isProcessing) return

  store.addMessage({ role: 'user', content: text, sources: [], mode: 'qa' })
  inputText.value = ''

  store.isProcessing = true

  const fetchSSE = () => {
    const url = '/api/chat'
    const payload = JSON.stringify({
      message: text,
      session_id: store.sessionId,
    })

    fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: payload,
    }).then(async (response) => {
      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''
      let assistantMsgAdded = false

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() || ''

        for (const line of lines) {
          const trimmed = line.trim()
          if (!trimmed) continue

          if (trimmed.startsWith('event:')) {
            continue
          }

          if (trimmed.startsWith('data:')) {
            const jsonStr = trimmed.substring(5).trim()
            if (!jsonStr) continue
            try {
              const data = JSON.parse(jsonStr)

              if (data.content) {
                if (!assistantMsgAdded) {
                  store.addMessage({ role: 'assistant', content: data.content, sources: [], mode: '' })
                  assistantMsgAdded = true
                } else {
                  store.updateLastMessage(data.content)
                }
              }

              if (data.sources) {
                store.setLastMessageSources(data.sources, data.mode || 'qa')
              }
            } catch {
              // 忽略解析错误
            }
          }
        }
      }

      store.isProcessing = false
    }).catch(() => {
      store.isProcessing = false
      store.addMessage({ role: 'assistant', content: '抱歉，请求发生错误，请稍后重试。', sources: [], mode: 'qa' })
    })
  }

  fetchSSE()
}
</script>

<style scoped>
.message-input-area {
  padding: 16px 24px;
  border-top: 1px solid #e4e7ed;
  background: #fff;
}

.input-wrapper {
  display: flex;
  gap: 10px;
  align-items: flex-end;
}

.input-wrapper :deep(.el-textarea__inner) {
  border-radius: 10px;
  font-size: 14px;
  line-height: 1.6;
}

.send-btn {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  flex-shrink: 0;
}

.compile-status {
  margin-top: 10px;
  display: flex;
  align-items: center;
  gap: 12px;
}

.compile-status :deep(.el-progress) {
  flex: 1;
  max-width: 300px;
}

.compile-text {
  font-size: 12px;
  color: #909399;
}
</style>
