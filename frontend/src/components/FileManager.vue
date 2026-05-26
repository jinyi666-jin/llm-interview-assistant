<template>
  <div class="file-manager">
    <div class="upload-section">
      <el-upload
        ref="uploadRef"
        :auto-upload="false"
        :on-change="handleFileChange"
        :limit="1"
        accept=".pdf,.txt,.docx"
        drag
      >
        <el-icon class="upload-icon"><UploadFilled /></el-icon>
        <div class="upload-text">将文件拖到此处或点击上传</div>
        <div class="upload-hint">支持 PDF、TXT、DOCX 格式</div>
      </el-upload>

      <div v-if="pendingFile" class="pending-file">
        <el-tag closable @close="pendingFile = null">{{ pendingFile.name }}</el-tag>
        <el-button type="primary" size="small" @click="handleUpload" :loading="uploading">
          上传并编译
        </el-button>
      </div>
    </div>

    <div v-if="compiling" class="compile-progress">
      <el-steps :active="compileStep" finish-status="success" align-center>
        <el-step title="上传" />
        <el-step title="解析" />
        <el-step title="编译" />
        <el-step title="完成" />
      </el-steps>
      <p class="progress-text">{{ compileMsg }}</p>
    </div>

    <el-divider />

    <div class="file-list-section">
      <div class="section-header">
        <h4>已上传文件</h4>
        <el-button type="danger" size="small" text @click="handleClearAll" :disabled="files.length === 0">
          清空知识库
        </el-button>
      </div>

      <el-table :data="files" v-if="files.length > 0" style="width: 100%" max-height="300">
        <el-table-column prop="filename" label="文件名" min-width="180" show-overflow-tooltip />
        <el-table-column prop="upload_time" label="上传时间" width="160" />
        <el-table-column prop="compile_status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusType(row.compile_status)" size="small">
              {{ statusLabel(row.compile_status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="80">
          <template #default="{ row }">
            <el-button type="danger" size="small" text @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div v-else class="empty-files">
        <el-empty description="暂无文件，请上传文档构建知识库" :image-size="80" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAppStore } from '../store/index.js'
import { uploadFile } from '../api/index.js'

const emit = defineEmits(['close'])
const store = useAppStore()
const files = computed(() => store.files)
const pendingFile = ref(null)
const uploading = ref(false)
const compiling = ref(false)
const compileStep = ref(0)
const compileMsg = ref('')

function handleFileChange(file) {
  pendingFile.value = file.raw
}

function statusType(status) {
  const types = { pending: 'info', compiling: 'warning', completed: 'success', failed: 'danger' }
  return types[status] || 'info'
}

function statusLabel(status) {
  const labels = { pending: '待编译', compiling: '编译中', completed: '已完成', failed: '失败' }
  return labels[status] || status
}

async function handleUpload() {
  if (!pendingFile.value) return
  uploading.value = true
  try {
    const res = await uploadFile(pendingFile.value)
    if (res.data.code !== 200) {
      ElMessage.error(res.data.msg || '上传失败')
      return
    }
    ElMessage.success('文件上传成功，开始编译...')
    pendingFile.value = null
    await store.loadFiles()
    await startCompile()
  } catch (e) {
    ElMessage.error('上传失败: ' + (e.response?.data?.msg || e.message))
  } finally {
    uploading.value = false
  }
}

function startCompile() {
  return new Promise((resolve) => {
    compiling.value = true
    compileStep.value = 0
    compileMsg.value = '正在连接服务...'

    const payload = JSON.stringify({})
    fetch('/api/compile', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: payload,
    }).then(async (response) => {
      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''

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
            const eventName = trimmed.substring(6).trim()
            if (eventName === 'complete') {
              compileStep.value = 3
              compileMsg.value = '编译完成'
              ElMessage.success('编译完成')
            } else if (eventName === 'error') {
              compileMsg.value = '编译失败'
              ElMessage.error('编译失败，请重试')
            }
          } else if (trimmed.startsWith('data:')) {
            const jsonStr = trimmed.substring(5).trim()
            if (!jsonStr) continue
            try {
              const data = JSON.parse(jsonStr)
              if (data.status === 'parsing') {
                compileStep.value = 1
                compileMsg.value = data.message
              } else if (data.status === 'compiling') {
                compileStep.value = 2
                compileMsg.value = data.message
                store.compileProgress = data
              } else if (data.message) {
                compileMsg.value = data.message
              }
            } catch {
              // 忽略
            }
          }
        }
      }

      compiling.value = false
      store.isCompiling = false
      await store.loadFiles()
      resolve()
    }).catch(() => {
      compiling.value = false
      store.isCompiling = false
      ElMessage.error('编译请求失败')
      resolve()
    })
  })
}

async function handleDelete(fileId) {
  try {
    await ElMessageBox.confirm('确认删除此文件？', '提示', { type: 'warning' })
  } catch {
    return
  }
  await store.removeFile(fileId)
  ElMessage.success('已删除')
}

async function handleClearAll() {
  try {
    await ElMessageBox.confirm('确认清空所有知识库数据？此操作不可恢复。', '警告', {
      type: 'warning',
      confirmButtonClass: 'el-button--danger',
    })
  } catch {
    return
  }
  await store.clearAllKnowledge()
  ElMessage.success('知识库已清空')
}
</script>

<style scoped>
.file-manager {
  padding: 4px 0;
}

.upload-section {
  margin-bottom: 8px;
}

.upload-icon {
  font-size: 40px;
  color: #c0c4cc;
}

.upload-text {
  font-size: 14px;
  color: #606266;
  margin-top: 8px;
}

.upload-hint {
  font-size: 12px;
  color: #c0c4cc;
  margin-top: 4px;
}

.pending-file {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-top: 12px;
}

.compile-progress {
  margin: 16px 0;
}

.progress-text {
  text-align: center;
  font-size: 13px;
  color: #909399;
  margin-top: 12px;
}

.file-list-section {
  margin-top: 4px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.section-header h4 {
  font-size: 15px;
  color: #303133;
}

.empty-files {
  padding: 20px 0;
}
</style>