<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-content" @click.stop>
      <div class="modal-header">
        <h3>
          <Upload :size="20" class="header-icon" />
          上传评论文件
        </h3>
        <button class="close-btn" @click="$emit('close')">
          <X :size="20" />
        </button>
      </div>

      <div
        class="upload-area"
        :class="{ 'drag-over': isDragging }"
        @drop.prevent="handleDrop"
        @dragover.prevent="isDragging = true"
        @dragleave.prevent="isDragging = false"
        @click="triggerFileSelect"
      >
        <div v-if="!selectedFile" class="upload-hint">
          <FileUp :size="32" class="upload-icon" />
          <p class="main-text">拖拽文件到此处，或点击选择文件</p>
          <p class="supported-formats">支持格式: Excel (.xlsx) / CSV / TXT · 最大 10MB</p>
        </div>
        <div v-else class="selected-file-info">
          <FileText :size="24" class="file-icon" />
          <p class="filename">{{ selectedFile.name }}</p>
          <p class="filesize">{{ formatFileSize(selectedFile.size) }}</p>
        </div>
      </div>

      <div v-if="fileInfo" class="file-preview">
        <div class="preview-header">
          <FileCheck :size="16" />
          文件信息
        </div>
        <div class="preview-content">
          <div class="info-row">
            <span class="label">文件名</span>
            <span class="value">{{ fileInfo.filename }}</span>
          </div>
          <div class="info-row">
            <span class="label">评论数</span>
            <span class="value highlight">{{ fileInfo.comment_count }} 条</span>
          </div>
          <div class="info-row">
            <span class="label">识别列</span>
            <span class="value">{{ fileInfo.column_name }}</span>
          </div>
          <div class="preview-list">
            <div class="preview-label">前5条预览:</div>
            <ul>
              <li v-for="(comment, index) in fileInfo.preview" :key="index">
                {{ comment }}
              </li>
            </ul>
          </div>
        </div>
      </div>

      <div v-if="isUploading" class="loading">
        <span class="spinner"></span>
        正在上传并解析文件...
      </div>

      <div v-if="errorMessage" class="error-message">
        <AlertCircle :size="16" />
        {{ errorMessage }}
      </div>

      <div class="modal-actions">
        <button class="btn btn-secondary" @click="$emit('close')">
          取消
        </button>
        <button
          class="btn btn-primary"
          :disabled="!fileInfo || isUploading"
          @click="handleConfirm"
        >
          <Play :size="16" />
          开始分析
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { Upload, X, FileUp, FileText, FileCheck, AlertCircle, Play } from 'lucide-vue-next'
import { uploadFile } from '../api/client'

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
  inset: 0;
  background: var(--color-overlay);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: var(--z-modal);
  padding: 20px;
  backdrop-filter: blur(4px);
}

.modal-content {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
  width: 100%;
  max-width: 520px;
  max-height: 85vh;
  overflow-y: auto;
  padding: 0;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid var(--color-border);
}

.modal-header h3 {
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: var(--color-text-primary);
}

.header-icon {
  color: var(--color-primary);
}

.close-btn {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: transparent;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.close-btn:hover {
  background: var(--color-surface-hover);
  color: var(--color-text-primary);
  border-color: var(--color-border-strong);
}

.upload-area {
  margin: 20px 24px;
  border: 2px dashed var(--color-border-strong);
  border-radius: var(--radius-lg);
  padding: 40px 24px;
  text-align: center;
  cursor: pointer;
  transition: all var(--transition-base);
}

.upload-area:hover {
  border-color: var(--color-primary);
  background: var(--color-primary-subtle);
}

.upload-area.drag-over {
  border-color: var(--color-primary);
  background: var(--color-primary-subtle);
}

.upload-hint {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.upload-icon {
  color: var(--color-text-tertiary);
}

.upload-area:hover .upload-icon {
  color: var(--color-primary);
}

.main-text {
  font-size: 14px;
  color: var(--color-text-primary);
  margin: 0;
}

.supported-formats {
  font-size: 12px;
  color: var(--color-text-tertiary);
  margin: 0;
}

.selected-file-info {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.file-icon {
  color: var(--color-primary);
}

.selected-file-info .filename {
  font-weight: 600;
  color: var(--color-text-primary);
  margin: 0;
}

.selected-file-info .filesize {
  font-size: 13px;
  color: var(--color-text-secondary);
  margin: 0;
}

.file-preview {
  margin: 0 24px 20px;
  background: var(--color-bg);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.preview-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  background: var(--color-surface-elevated);
  border-bottom: 1px solid var(--color-border);
  font-weight: 600;
  font-size: 13px;
  color: var(--color-text-primary);
}

.preview-header svg {
  color: var(--color-positive);
}

.preview-content {
  padding: 16px;
}

.info-row {
  display: flex;
  justify-content: space-between;
  padding: 8px 0;
  border-bottom: 1px solid var(--color-border);
}

.info-row:last-of-type {
  border-bottom: none;
}

.info-row .label {
  color: var(--color-text-secondary);
  font-size: 13px;
}

.info-row .value {
  color: var(--color-text-primary);
  font-size: 13px;
}

.info-row .value.highlight {
  font-family: var(--font-mono);
  font-weight: 600;
  color: var(--color-primary);
}

.preview-list {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid var(--color-border);
}

.preview-label {
  font-size: 12px;
  color: var(--color-text-secondary);
  margin-bottom: 8px;
}

.preview-list ul {
  margin: 0;
  padding-left: 16px;
}

.preview-list li {
  margin: 6px 0;
  color: var(--color-text-primary);
  font-size: 13px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.loading {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  padding: 20px;
  margin: 0 24px;
  color: var(--color-primary);
  font-size: 14px;
}

.spinner {
  width: 16px;
  height: 16px;
  border: 2px solid var(--color-primary-subtle);
  border-top-color: var(--color-primary);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.error-message {
  display: flex;
  align-items: center;
  gap: 8px;
  background: var(--color-negative-subtle);
  color: var(--color-negative-text);
  padding: 12px 16px;
  border-radius: var(--radius-md);
  margin: 0 24px 20px;
  font-size: 13px;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 20px 24px;
  border-top: 1px solid var(--color-border);
}

.btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  border-radius: var(--radius-md);
  font-family: var(--font-body);
  font-size: 14px;
  font-weight: 500;
  border: none;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.btn-primary {
  background: var(--color-primary);
  color: #fff;
}

.btn-primary:hover:not(:disabled) {
  background: var(--color-primary-hover);
  box-shadow: var(--shadow-glow-primary);
}

.btn-primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-secondary {
  background: var(--color-surface-elevated);
  color: var(--color-text-secondary);
  border: 1px solid var(--color-border);
}

.btn-secondary:hover {
  background: var(--color-surface-hover);
  color: var(--color-text-primary);
  border-color: var(--color-border-strong);
}
</style>
