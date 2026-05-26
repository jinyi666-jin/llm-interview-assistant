<template>
  <div id="app-container">
    <Sidebar />
    <div class="main-area">
      <ChatWindow />
      <MessageInput />
    </div>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useAppStore } from './store/index.js'
import Sidebar from './components/Sidebar.vue'
import ChatWindow from './components/ChatWindow.vue'
import MessageInput from './components/MessageInput.vue'

const store = useAppStore()

onMounted(async () => {
  await store.initSession()
  await store.loadFiles()
  await store.loadHistory()
  await store.loadSessions()
})
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body, #app {
  height: 100%;
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Microsoft YaHei', Arial, sans-serif;
}

#app-container {
  display: flex;
  height: 100vh;
  background: #f5f7fa;
}

.main-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
}
</style>