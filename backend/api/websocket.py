"""
WebSocket 进度 API 路由
提供实时任务进度推送的 WebSocket 接口
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from services.broadcaster import broadcaster
from services.task_manager import task_manager


# 创建路由器
router = APIRouter(tags=["WebSocket"])


@router.websocket("/ws/progress/{task_id}")
async def websocket_progress(websocket: WebSocket, task_id: str):
    """
    WebSocket 进度推送端点

    连接后实时接收任务进度更新

    消息类型:
    - status: { "type": "status", "task_id": "xxx", "status": "processing", "progress": 50, "current": 50, "total": 100 }
    - progress: { "type": "progress", "task_id": "xxx", "current": 50, "total": 100, "percent": 50 }
    - completed: { "type": "completed", "task_id": "xxx", "result_id": "xxx" }
    - error: { "type": "error", "task_id": "xxx", "message": "xxx" }
    - cancelled: { "type": "cancelled", "task_id": "xxx" }

    客户端指令:
    - cancel: 取消当前任务
    """
    await broadcaster.connect(task_id, websocket)

    try:
        # 发送当前状态（如果任务已存在）
        task = task_manager.get_task(task_id)
        if task:
            await websocket.send_json({
                "type": "status",
                "task_id": task_id,
                "status": task.status.value,
                "progress": task.progress,
                "current": task.current_item,
                "total": task.total_items
            })

        # 保持连接，等待广播消息
        while True:
            # 接收客户端消息（用于心跳或控制）
            data = await websocket.receive_text()

            # 可以处理客户端指令，如取消任务
            if data == "cancel":
                if task_manager.cancel_task(task_id):
                    await websocket.send_json({
                        "type": "cancelled",
                        "task_id": task_id
                    })
                    break

    except WebSocketDisconnect:
        pass
    finally:
        broadcaster.disconnect(task_id, websocket)
