import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 60000,
})

export function uploadFile(file) {
  const formData = new FormData()
  formData.append('file', file)
  return api.post('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export function compileKnowledge(fileId) {
  return api.post('/compile', fileId ? { file_id: fileId } : {})
}

export function getFiles() {
  return api.get('/files')
}

export function deleteFile(fileId) {
  return api.delete(`/files/${fileId}`)
}

export function clearKnowledge() {
  return api.delete('/files/clear')
}

export function checkKnowledge() {
  return api.post('/check')
}

export function newChat() {
  return api.post('/chat/new')
}

export function clearChat(sessionId) {
  return api.delete(`/chat/${sessionId}`)
}

export function getChatHistory(sessionId) {
  return api.get(`/chat/${sessionId}/history`)
}

export function getSessions() {
  return api.get('/chat/sessions')
}

export function createChatSSEUrl(message, sessionId) {
  return `/api/chat`
}

export default api