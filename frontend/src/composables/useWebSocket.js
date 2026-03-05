/**
 * WebSocket 进度监控封装
 * 用于实时获取分析任务进度
 */
import { ref, onUnmounted } from 'vue'

/**
 * 使用 WebSocket 监控任务进度
 * @param {string} taskId - 任务ID
 * @returns {Object} - 包含 progress, status, resultId, error, connect, disconnect
 */
export function useWebSocket(taskId) {
  // 响应式状态
  const progress = ref({ current: 0, total: 0, percent: 0 })
  const status = ref('pending')
  const resultId = ref(null)
  const error = ref(null)

  let ws = null

  /**
   * 建立 WebSocket 连接
   */
  function connect() {
    if (!taskId) return

    // 构建 WebSocket URL
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const host = window.location.hostname || 'localhost'
    const port = '8000'  // 后端端口
    const wsUrl = `${protocol}//${host}:${port}/ws/progress/${taskId}`

    ws = new WebSocket(wsUrl)

    ws.onopen = () => {
      console.log('WebSocket connected:', taskId)
    }

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)

        switch (data.type) {
          case 'status':
          case 'progress':
            // 进度更新
            progress.value = {
              current: data.current,
              total: data.total,
              percent: data.percent
            }
            status.value = data.status || 'processing'
            break

          case 'completed':
            // 任务完成
            status.value = 'completed'
            resultId.value = data.result_id
            disconnect()
            break

          case 'error':
            // 任务失败
            status.value = 'failed'
            error.value = data.message
            disconnect()
            break

          case 'cancelled':
            status.value = 'cancelled'
            disconnect()
            break

          default:
            console.log('Unknown message type:', data.type)
        }
      } catch (e) {
        console.error('Failed to parse WebSocket message:', e)
      }
    }

    ws.onerror = (event) => {
      console.error('WebSocket error:', event)
      error.value = 'WebSocket connection error'
    }

    ws.onclose = () => {
      console.log('WebSocket disconnected:', taskId)
    }
  }

  /**
   * 断开 WebSocket 连接
   */
  function disconnect() {
    if (ws) {
      ws.close()
      ws = null
    }
  }

  /**
   * 发送取消指令
   */
  function cancel() {
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send('cancel')
    }
  }

  // 组件卸载时自动断开连接
  onUnmounted(disconnect)

  return {
    progress,
    status,
    resultId,
    error,
    connect,
    disconnect,
    cancel
  }
}
