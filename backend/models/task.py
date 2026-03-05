"""
任务状态模型
用于异步任务管理和 WebSocket 通信
"""

from pydantic import BaseModel, Field
from enum import Enum
from datetime import datetime
from typing import Optional


class TaskStatus(str, Enum):
    """任务状态枚举"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class TaskInfo(BaseModel):
    """任务信息模型"""
    task_id: str = Field(..., description="任务ID")
    status: TaskStatus = Field(default=TaskStatus.PENDING, description="任务状态")
    progress: int = Field(default=0, ge=0, le=100, description="进度百分比")
    current_item: int = Field(default=0, ge=0, description="当前处理项")
    total_items: int = Field(default=0, ge=0, description="总项数")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")
    started_at: Optional[datetime] = Field(default=None, description="开始时间")
    completed_at: Optional[datetime] = Field(default=None, description="完成时间")
    result_id: Optional[str] = Field(default=None, description="结果ID")
    error: Optional[str] = Field(default=None, description="错误信息")

    model_config = {
        "json_schema_extra": {
            "example": {
                "task_id": "task_20250305_abc123",
                "status": "processing",
                "progress": 50,
                "current_item": 50,
                "total_items": 100,
                "created_at": "2025-03-05T10:00:00",
                "started_at": "2025-03-05T10:00:05",
                "completed_at": None,
                "result_id": None,
                "error": None
            }
        }
    }


class TaskCreate(BaseModel):
    """创建任务请求"""
    comments: Optional[list[str]] = Field(default=None, description="评论列表")
    file_id: Optional[str] = Field(default=None, description="文件ID")

    model_config = {
        "json_schema_extra": {
            "example": {
                "comments": ["评论1", "评论2"],
                "file_id": None
            }
        }
    }


class TaskProgress(BaseModel):
    """任务进度消息（用于 WebSocket）"""
    type: str = Field(default="progress", description="消息类型")
    task_id: str = Field(..., description="任务ID")
    current: int = Field(..., description="当前项")
    total: int = Field(..., description="总数")
    percent: int = Field(..., description="百分比")


class TaskCompleted(BaseModel):
    """任务完成消息（用于 WebSocket）"""
    type: str = Field(default="completed", description="消息类型")
    task_id: str = Field(..., description="任务ID")
    result_id: str = Field(..., description="结果ID")


class TaskError(BaseModel):
    """任务错误消息（用于 WebSocket）"""
    type: str = Field(default="error", description="消息类型")
    task_id: str = Field(..., description="任务ID")
    message: str = Field(..., description="错误信息")
