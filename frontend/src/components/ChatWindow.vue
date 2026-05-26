<template>
  <div class="chat-window" ref="chatContainer">
    <div v-if="store.messages.length === 0" class="empty-state">
      <div class="empty-icon">
        <el-icon :size="64"><ChatDotRound /></el-icon>
      </div>
      <h3>智能面试助手</h3>
      <p>上传文档构建知识库，然后开始智能问答</p>
      <div class="feature-tips">
        <el-tag>知识库问答</el-tag>
        <el-tag>内容分析归纳</el-tag>
        <el-tag>智能任务处理</el-tag>
      </div>
    </div>

    <div v-for="(msg, idx) in store.messages" :key="idx" :class="['message-row', msg.role]">
      <div class="message-avatar">
        <el-avatar :size="36" v-if="msg.role === 'user'">
          <el-icon :size="20"><User /></el-icon>
        </el-avatar>
        <el-avatar :size="36" v-else style="background: #7c8aff">
          <el-icon :size="20"><Cpu /></el-icon>
        </el-avatar>
      </div>
      <div class="message-bubble">
        <div class="message-content" v-html="renderMarkdown(msg.content)"></div>
        <div v-if="msg.role === 'assistant' && msg.sources && msg.sources.length > 0" class="message-sources">
          <el-divider />
          <div class="sources-title">
            <el-icon><Link /></el-icon>
            <span>参考来源</span>
          </div>
          <div v-for="(src, sIdx) in msg.sources" :key="sIdx" class="source-item">
            <el-tag size="small" type="info">{{ src.source }}</el-tag>
            <span class="source-excerpt">{{ src.content }}</span>
          </div>
        </div>
        <div v-if="msg.role === 'assistant' && msg.mode && msg.mode !== 'qa'" class="task-mode-badge">
          <el-tag size="small" type="warning">
            {{ modeLabel(msg.mode) }}
          </el-tag>
        </div>
      </div>
    </div>

    <div v-if="store.isProcessing" class="message-row assistant">
      <div class="message-avatar">
        <el-avatar :size="36" style="background: #7c8aff">
          <el-icon :size="20"><Cpu /></el-icon>
        </el-avatar>
      </div>
      <div class="message-bubble">
        <div class="loading-dots">
          <span></span><span></span><span></span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, nextTick, onMounted } from 'vue'
import { useAppStore } from '../store/index.js'

const store = useAppStore()
const chatContainer = ref(null)

function renderMarkdown(text) {
  if (!text) return ''
  return text
    .replace(/\n/g, '<br>')
    .replace(/##\s+(.+)/g, '<h3>$1</h3>')
    .replace(/###\s+(.+)/g, '<h4>$1</h4>')
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/- (.+)/g, '&bull; $1')
}

function modeLabel(mode) {
  const labels = {
    knowledge_summary: '知识汇总',
    text_analysis: '文本分析',
    content_expand: '内容拓展',
  }
  return labels[mode] || mode
}

function scrollToBottom() {
  nextTick(() => {
    if (chatContainer.value) {
      chatContainer.value.scrollTop = chatContainer.value.scrollHeight
    }
  })
}

watch(() => store.messages.length, scrollToBottom)

onMounted(() => {
  scrollToBottom()
})
</script>

<style scoped>
.chat-window {
  flex: 1;
  overflow-y: auto;
  padding: 20px 24px;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #999;
}

.empty-icon {
  color: #c0c4cc;
  margin-bottom: 16px;
}

.empty-state h3 {
  font-size: 22px;
  color: #606266;
  margin-bottom: 8px;
}

.empty-state p {
  font-size: 14px;
  margin-bottom: 20px;
}

.feature-tips {
  display: flex;
  gap: 8px;
}

.message-row {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.message-row.user {
  flex-direction: row-reverse;
}

.message-avatar {
  flex-shrink: 0;
}

.message-bubble {
  max-width: 75%;
  background: #fff;
  border-radius: 12px;
  padding: 14px 18px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
}

.message-row.user .message-bubble {
  background: #7c8aff;
  color: #fff;
}

.message-content {
  font-size: 14px;
  line-height: 1.7;
  word-break: break-word;
}

.message-content :deep(h3) {
  font-size: 15px;
  margin: 8px 0 4px;
  color: inherit;
}

.message-content :deep(h4) {
  font-size: 14px;
  margin: 6px 0 3px;
  color: inherit;
}

.message-sources {
  margin-top: 8px;
}

.sources-title {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #999;
  margin-bottom: 6px;
}

.source-item {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}

.source-excerpt {
  font-size: 12px;
  color: #909399;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 300px;
}

.task-mode-badge {
  margin-top: 8px;
}

.loading-dots {
  display: flex;
  gap: 6px;
  padding: 8px 0;
}

.loading-dots span {
  width: 8px;
  height: 8px;
  background: #c0c4cc;
  border-radius: 50%;
  animation: dotPulse 1.4s infinite ease-in-out both;
}

.loading-dots span:nth-child(1) { animation-delay: -0.32s; }
.loading-dots span:nth-child(2) { animation-delay: -0.16s; }
.loading-dots span:nth-child(3) { animation-delay: 0s; }

@keyframes dotPulse {
  0%, 80%, 100% { transform: scale(0); opacity: 0.3; }
  40% { transform: scale(1); opacity: 1; }
}
</style>