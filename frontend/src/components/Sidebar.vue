<template>
  <div class="sidebar">
    <div class="sidebar-header">
      <h2>智能面试助手</h2>
      <p>AI 面试辅助</p>
    </div>

    <div class="sidebar-menu">
      <el-button type="primary" @click="handleNewChat" class="menu-btn">
        <el-icon><Plus /></el-icon>
        <span>新建会话</span>
      </el-button>

      <div v-if="store.sessions.length > 0" class="history-section">
        <p class="history-title">历史会话</p>
        <el-menu class="history-menu" :default-active="store.sessionId">
          <el-menu-item
            v-for="session in store.sessions"
            :key="session.session_id"
            :index="session.session_id"
            @click="handleSwitchSession(session.session_id)"
            class="history-item"
          >
            <el-icon><Message /></el-icon>
            <span class="history-content">{{ session.last_message || '空会话' }}</span>
            <span class="history-time">{{ formatTime(session.created_at) }}</span>
          </el-menu-item>
        </el-menu>
      </div>

      <el-button @click="handleClearChat" class="menu-btn">
        <el-icon><Delete /></el-icon>
        <span>清空对话</span>
      </el-button>

      <el-divider />

      <el-button @click="showFileManager = true" class="menu-btn">
        <el-icon><FolderOpened /></el-icon>
        <span>知识库管理</span>
      </el-button>

      <el-button @click="handleCheck" :loading="checking" class="menu-btn">
        <el-icon><CircleCheck /></el-icon>
        <span>知识库自检</span>
      </el-button>
    </div>

    <div class="sidebar-footer">
      <p>DeepSeek API</p>
    </div>

    <el-dialog v-model="showFileManager" title="知识库管理" width="680px" destroy-on-close>
      <FileManager @close="showFileManager = false" />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { useAppStore } from '../store/index.js'
import { checkKnowledge } from '../api/index.js'
import FileManager from './FileManager.vue'

const store = useAppStore()
const showFileManager = ref(false)
const checking = ref(false)

watch(
  () => store.sessionId,
  async () => {
    await store.loadSessions()
  }
)

async function handleNewChat() {
  await store.newSession()
  ElMessage.success('已创建新会话')
}

async function handleSwitchSession(sessionId) {
  await store.switchSession(sessionId)
  ElMessage.success('已切换会话')
}

async function handleClearChat() {
  await store.clearCurrentChat()
  ElMessage.success('对话已清空')
}

function formatTime(dateStr) {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  const now = new Date()
  const diff = now - date
  const minutes = Math.floor(diff / 60000)
  const hours = Math.floor(diff / 3600000)
  const days = Math.floor(diff / 86400000)
  
  if (minutes < 1) return '刚刚'
  if (minutes < 60) return `${minutes}分钟前`
  if (hours < 24) return `${hours}小时前`
  if (days < 7) return `${days}天前`
  return date.toLocaleDateString('zh-CN')
}

async function handleCheck() {
  checking.value = true
  try {
    const res = await checkKnowledge()
    if (res.data.code === 200 && res.data.data.issues.length > 0) {
      const issues = res.data.data.issues
      ElMessage({
        message: issues[0].substring(0, 200),
        type: 'info',
        duration: 5000,
        showClose: true,
      })
    } else {
      ElMessage.success('知识库自检完成，未发现异常')
    }
  } catch {
    ElMessage.error('自检失败，请稍后重试')
  } finally {
    checking.value = false
  }
}
</script>

<style scoped>
.sidebar {
  width: 240px;
  background: #1a1a2e;
  color: #eee;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
}

.sidebar-header {
  padding: 24px 20px 16px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.sidebar-header h2 {
  font-size: 20px;
  font-weight: 700;
  color: #7c8aff;
  letter-spacing: 1px;
}

.sidebar-header p {
  font-size: 12px;
  color: #888;
  margin-top: 4px;
}

.sidebar-menu {
  flex: 1;
  padding: 16px 12px;
}

.menu-btn {
  width: 100%;
  margin-bottom: 8px;
  justify-content: flex-start;
}

.menu-btn span {
  margin-left: 6px;
}

.history-section {
  margin-bottom: 12px;
}

.history-title {
  font-size: 12px;
  color: #666;
  margin-bottom: 8px;
  padding-left: 8px;
}

.history-menu {
  background: transparent;
  border: none;
}

.history-item {
  padding: 8px 12px !important;
  margin-bottom: 4px;
  border-radius: 6px;
  cursor: pointer;
  transition: background 0.2s;
}

.history-item:hover {
  background: rgba(255, 255, 255, 0.1);
}

.history-item.is-active {
  background: rgba(124, 138, 255, 0.2);
  color: #7c8aff;
}

.history-content {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 13px;
  color: #ddd;
}

.history-time {
  font-size: 11px;
  color: #666;
  margin-left: 8px;
}

.sidebar-footer {
  padding: 12px 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
  font-size: 12px;
  color: #555;
  text-align: center;
}
</style>