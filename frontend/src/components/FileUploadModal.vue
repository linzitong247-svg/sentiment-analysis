<template>
  <div v-if="visible" class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-content" @click.stop>
      <h3>上传评论文件</h3>

      <div
        class="upload-area"
        :class="{ 'drag-over': isDragging }"
        @drop.prevent="handleDrop"
        @dragover.prevent="isDragging = true"
        @dragleave.prevent="isDragging = false"
        @click="triggerFileSelect"
      >
        <div v-if="!selectedFile" class="upload-hint">
          <p>拖拽文件到此处，或点击选择文件</p>
          <p class="supported-formats">支持格式: Excel (.xlsx) / CSV / TXT</p>
        </div>
        <div v-else class="selected-file-info">
          <p class="filename">{{ selectedFile.name }}</p>
          <p class="filesize">{{ formatFileSize(selectedFile.size) }}</p>
        </div>
      </div>

      <div v-if="fileInfo" class="file-preview">
        <div class="preview-header">文件信息</div>
        <div class="preview-content">
          <p>文件名: {{ fileInfo.filename }}</p>
          <p>评论数: {{ fileInfo.comment_count }}</p>
          <p>识别列: {{ fileInfo.column_name }}</p>
          <p>前5条预览:</p>
          <ul class="preview-list">
            <li v-for="(comment, index) in fileInfo.preview" :key="index">
              {{ comment }}
            </li>
          </ul>
        </div>
      </div>

      <div v-if="isUploading" class="loading">
        <p>正在上传并解析文件...</p>
      </div>

      <div v-if="errorMessage" class="error-message">
        <p>{{ errorMessage }}</p>
      </div>

      <div class="modal-actions">
        <button class="btn-cancel" @click="$emit('close')">取消</button>
        <button
          class="btn-confirm"
          :disabled="!fileInfo || isUploading"
          @click="handleConfirm"
        >
          开始分析
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { uploadFile } from '../api/client'

defineProps({
  visible: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['close', 'confirm'])

const isDragging = ref(false)
const selectedFile = ref(null)
const fileInfo = ref(null)
const isUploading = ref(false)
const errorMessage = ref('')

function formatFileSize(bytes) {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB'
  return (bytes / 1024 / 1024).toFixed(2) + ' MB'
}

async function handleDrop(event) {
  const files = event.dataTransfer.files
  if (files.length > 0) {
    await processFile(files[0])
  }
}

function triggerFileSelect() {
  const input = document.createElement('input')
  input.type = 'file'
  input.accept = '.xlsx,.csv,.txt'
  input.onchange = async (e) => {
    if (e.target.files.length > 0) {
      await processFile(e.target.files[0])
    }
  }
  input.click()
}

async function processFile(file) {
  const ext = file.name.toLowerCase().split('.').pop()
  if (!['xlsx', 'csv', 'txt'].includes(ext)) {
    errorMessage.value = '不支持的文件格式，请上传 .xlsx, .csv 或 .txt 文件'
    return
  }

  if (file.size > 10 * 1024 * 1024) {
    errorMessage.value = '文件大小超过 10MB 限制'
    return
  }

  selectedFile.value = file
  errorMessage.value = ''
  isUploading.value = true

  try {
    const result = await uploadFile(file)
    fileInfo.value = result
  } catch (error) {
    errorMessage.value = error.response?.data?.detail || '上传失败，请重试'
    selectedFile.value = null
  } finally {
    isUploading.value = false
  }
}

function handleConfirm() {
  if (fileInfo.value) {
    emit('confirm', fileInfo.value)
    selectedFile.value = null
    fileInfo.value = null
    errorMessage.value = ''
  }
}
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 12px;
  padding: 24px;
  width: 90%;
  max-width: 500px;
  max-height: 80vh;
  overflow-y: auto;
}

.modal-content h3 {
  margin: 0 0 20px 0;
  color: #333;
}

.upload-area {
  border: 2px dashed #ccc;
  border-radius: 8px;
  padding: 40px 20px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
}

.upload-area:hover {
  border-color: #4a90d2;
  background: #f8f9ff;
}

.upload-area.drag-over {
  border-color: #4a90d2;
  background: #e8f4ff;
}

.upload-hint p {
  margin: 10px 0;
  color: #666;
}

.supported-formats {
  font-size: 12px;
  color: #999;
}

.selected-file-info{
  color: #333;
}

.selected-file-info .filename{
  font-weight: bold;
}

.selected-file-info .filesize{
  color: #666;
  font-size: 14px;
}

.file-preview{
  margin-top: 20px;
  background: #f5f5f5;
  border-radius: 8px;
  padding: 16px;
}

.preview-header{
  font-weight: bold;
  margin-bottom: 12px;
  color: #333;
}

.preview-content p{
  margin: 8px 0;
  color: #666;
}

.preview-list{
  margin: 8px 0 0 0;
  padding-left: 20px;
}

.preview-list li{
  margin: 4px 0;
  color: #333;
  font-size: 14px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.loading{
  text-align: center;
  padding: 20px;
  color: #4a90d2;
}

.error-message{
  background: #ffebee;
  color: #c62828;
  padding: 12px;
  border-radius: 4px;
  margin-top: 12px;
}

.modal-actions{
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 24px;
}

.btn-cancel{
  padding: 10px 20px;
  border: 1px solid #ddd;
  background: white;
  border-radius: 4px;
  cursor: pointer;
}

.btn-cancel:hover{
  background: #f5f5f5;
}

.btn-confirm{
  padding: 10px 20px;
  border: none;
  background: #4a90d2;
  color: white;
  border-radius: 4px;
  cursor: pointer;
}

.btn-confirm:hover:not(:disabled){
  background: #357abd;
}

.btn-confirm:disabled{
  background: #ccc;
  cursor: not-allowed;
}
</style>
