"""WebSocket 进度广播器模块

用于实时推送任务处理进度到客户端。
"""

from fastapi import WebSocket
from typing import Dict, Set
import asyncio
import json


class ProgressBroadcaster:
    """WebSocket 进度广播器

    管理 WebSocket 连接并广播任务进度更新。

    Attributes:
        _connections: 存储 task_id 到 WebSocket 连接集合的映射
    """

    def __init__(self):
        """初始化广播器"""
        # task_id -> Set[WebSocket]
        self._connections: Dict[str, Set[WebSocket]] = {}

    async def connect(self, task_id: str, websocket: WebSocket) -> None:
        """建立 WebSocket 连接

        Args:
            task_id: 任务ID，用于标识订阅的任务
            websocket: WebSocket 连接对象
        """
        await websocket.accept()
        if task_id not in self._connections:
            self._connections[task_id] = set()
        self._connections[task_id].add(websocket)

    def disconnect(self, task_id: str, websocket: WebSocket) -> None:
        """断开 WebSocket 连接

        Args:
            task_id: 任务ID
            websocket: 要断开的 WebSocket 连接对象
        """
        if task_id in self._connections:
            self._connections[task_id].discard(websocket)
            if not self._connections[task_id]:
                del self._connections[task_id]

    async def broadcast_progress(self, task_id: str, current: int, total: int) -> None:
        """广播进度更新

        Args:
            task_id: 任务ID
            current: 当前进度值
            total: 总数
        """
        if task_id not in self._connections:
            return

        message = {
            "type": "progress",
            "task_id": task_id,
            "current": current,
            "total": total,
            "percent": int(current / total * 100) if total > 0 else 0
        }

        await self._broadcast(task_id, message)

    async def broadcast_completion(self, task_id: str, result_id: str) -> None:
        """广播任务完成

        Args:
            task_id: 任务ID
            result_id: 结果ID，用于获取分析结果
        """
        message = {
            "type": "completed",
            "task_id": task_id,
            "result_id": result_id
        }
        await self._broadcast(task_id, message)

    async def broadcast_error(self, task_id: str, error_message: str) -> None:
        """广播任务错误

        Args:
            task_id: 任务ID
            error_message: 错误信息
        """
        message = {
            "type": "error",
            "task_id": task_id,
            "message": error_message
        }
        await self._broadcast(task_id, message)

    async def _broadcast(self, task_id: str, message: dict) -> None:
        """内部广播方法

        向订阅指定任务的所有 WebSocket 连接发送消息，
        并自动清理已断开的连接。

        Args:
            task_id: 任务ID
            message: 要发送的消息字典
        """
        if task_id not in self._connections:
            return

        dead_connections: Set[WebSocket] = set()
        for websocket in self._connections[task_id]:
            try:
                await websocket.send_json(message)
            except Exception:
                dead_connections.add(websocket)

        # 清理断开的连接
        for ws in dead_connections:
            self.disconnect(task_id, ws)


# 全局广播器实例
broadcaster = ProgressBroadcaster()
