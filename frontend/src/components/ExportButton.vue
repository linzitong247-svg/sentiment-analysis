<template>
  <div class="export-container">
    <select v-model="selectedFormat" class="format-select">
      <option value="xlsx">Excel (.xlsx)</option>
      <option value="csv">CSV (.csv)</option>
      <option value="pdf">PDF (.pdf)</option>
    </select>
    <button
      class="export-btn"
      :disabled="isExporting"
      @click="handleExport"
    >
      {{ isExporting ? '导出中...' : '导出' }}
    </button>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { downloadExport } from '../api/client'

const props = defineProps({
  analysisId: {
    type: String,
    required: true
  }
})

const selectedFormat = ref('xlsx')
const isExporting = ref(false)

async function handleExport() {
  if (!props.analysisId) return

  isExporting.value = true

  try {
    await downloadExport(props.analysisId, selectedFormat.value)
  } catch (error) {
    console.error('Export failed:', error)
    alert('导出失败，请重试')
  } finally {
    isExporting.value = false
  }
}
</script>

<style scoped>
.export-container {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}
.format-select {
  padding: 8px 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  background: white;
  font-size: 14px;
  cursor: pointer;
}
.format-select:focus{
  outline: none;
  border-color: #4a90d2;
}
.export-btn{
  padding: 8px 16px;
  background: #4a90d2;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 14px;
  cursor: pointer;
  transition: background 0.2s;
}
.export-btn:hover:not(:disabled){
  background: #357abd;
}
.export-btn:disabled{
  background: #ccc;
  cursor: not-allowed;
}
</style>
