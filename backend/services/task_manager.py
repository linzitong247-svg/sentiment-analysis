"""任务管理器模块

用于管理异步任务的生命周期，包括创建、启动、进度更新、完成和失败等操作。
"""

import asyncio
from datetime import datetime
from typing import Dict, Optional, List
import uuid

from models.task import TaskStatus, TaskInfo
from config import MAX_TASK_TIMEOUT, MAX_CONCURRENT_TASKS
from services.broadcaster import broadcaster


class TaskManager:
    """任务管理器

    管理异步任务的生命周期，包括任务的创建、状态跟踪和并发控制。

    Attributes:
        _tasks: 存储任务ID到任务信息的映射
        _active_count: 当前活跃（处理中）的任务数量
    """

    def __init__(self):
        """初始化任务管理器"""
        self._tasks: Dict[str, TaskInfo] = {}
        self._active_count: int = 0

    def create_task(self, total_items: int) -> str:
        """创建新任务

        生成唯一的任务ID并创建任务信息对象。

        Args:
            total_items: 任务需要处理的总项数

        Returns:
            str: 新创建的任务ID
        """
        task_id = f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
        task = TaskInfo(
            task_id=task_id,
            status=TaskStatus.PENDING,
            total_items=total_items
        )
        self._tasks[task_id] = task
        return task_id

    def get_task(self, task_id: str) -> Optional[TaskInfo]:
        """获取任务信息

        Args:
            task_id: 任务ID

        Returns:
            Optional[TaskInfo]: 任务信息，如果任务不存在则返回None
        """
        return self._tasks.get(task_id)

    def start_task(self, task_id: str) -> None:
        """标记任务开始

        将任务状态设置为处理中，并记录开始时间。
        同时增加活跃任务计数。

        Args:
            task_id: 任务ID
        """
        if task_id in self._tasks:
            task = self._tasks[task_id]
            task.status = TaskStatus.PROCESSING
            task.started_at = datetime.now()
            self._active_count += 1

    def update_progress(self, task_id: str, current: int) -> None:
        """更新任务进度

        更新当前处理项和进度百分比。

        Args:
            task_id: 任务ID
            current: 当前已处理的项数
        """
        if task_id in self._tasks:
            task = self._tasks[task_id]
            task.current_item = current
            task.progress = int(current / task.total_items * 100) if task.total_items > 0 else 0

    def complete_task(self, task_id: str, result_id: str) -> None:
        """标记任务完成

        将任务状态设置为已完成，记录完成时间和结果ID。
        同时减少活跃任务计数。

        Args:
            task_id: 任务ID
            result_id: 分析结果ID
        """
        if task_id in self._tasks:
            task = self._tasks[task_id]
            task.status = TaskStatus.COMPLETED
            task.progress = 100
            task.current_item = task.total_items
            task.result_id = result_id
            task.completed_at = datetime.now()
            self._active_count = max(0, self._active_count - 1)

    def fail_task(self, task_id: str, error: str) -> None:
        """标记任务失败

        将任务状态设置为失败，记录错误信息。
        同时减少活跃任务计数。

        Args:
            task_id: 任务ID
            error: 错误信息
        """
        if task_id in self._tasks:
            task = self._tasks[task_id]
            task.status = TaskStatus.FAILED
            task.error = error
            task.completed_at = datetime.now()
            self._active_count = max(0, self._active_count - 1)

    def can_start_task(self) -> bool:
        """检查是否可以启动新任务

        根据最大并发任务数限制判断是否可以启动新任务。

        Returns:
            bool: 如果可以启动新任务返回True，否则返回False
        """
        return self._active_count < MAX_CONCURRENT_TASKS

    def cancel_task(self, task_id: str) -> bool:
        """取消任务

        只有处于等待状态的任务可以被取消。

        Args:
            task_id: 任务ID

        Returns:
            bool: 如果成功取消返回True，否则返回False
        """
        if task_id in self._tasks:
            task = self._tasks[task_id]
            if task.status == TaskStatus.PENDING:
                task.status = TaskStatus.FAILED
                task.error = "任务已取消"
                return True
        return False

    def get_all_tasks(self) -> List[TaskInfo]:
        """获取所有任务

        Returns:
            List[TaskInfo]: 所有任务信息的列表
        """
        return list(self._tasks.values())


# 全局任务管理器实例
task_manager = TaskManager()
