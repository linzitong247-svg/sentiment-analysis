"""
Pydantic 模型定义
用于请求/响应数据验证
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime


# =============================================================================
# 请求模型
# =============================================================================

class AnalyzeRequest(BaseModel):
    """分析评论请求"""
    comments: List[str] = Field(..., description="评论列表", min_length=1)

    class Config:   # API 文档中的示例
        json_schema_extra = {
            "example": {
                "comments": [
                    "包装精美，超出预期！",
                    "质量太差了，不满意"
                ]
            }
        }


class FileUploadRequest(BaseModel):
    """文件上传后分析请求"""
    file_id: str = Field(..., description="上传的文件ID")


# =============================================================================
# 响应模型
# =============================================================================

class CommentResult(BaseModel):
    """单条评论分析结果"""
    comment: str = Field(..., description="评论文本")
    sentiment: str = Field(..., description="情感类别")
    keywords: List[str] = Field(default_factory=list, description="关键词列表")


class AnalyzeResponse(BaseModel):
    """批量分析响应"""
    analysis_id: str = Field(..., description="分析任务ID")
    total_count: int = Field(..., description="总评论数")
    results: List[CommentResult] = Field(..., description="分析结果列表")
    status: str = Field(default="completed", description="任务状态")

    class Config:
        json_schema_extra = {
            "example": {
                "analysis_id": "analysis_20250202_001",
                "total_count": 2,
                "results": [
                    {
                        "comment": "包装精美，超出预期！",
                        "sentiment": "非常满意",
                        "keywords": ["包装", "精美", "超出预期"]
                    }
                ],
                "status": "completed"
            }
        }


class SentimentStats(BaseModel):
    """情感统计"""
    sentiment: str = Field(..., description="情感类别")
    count: int = Field(..., description="数量")
    percentage: float = Field(..., description="百分比")


class KeywordStats(BaseModel):
    """关键词统计"""
    keyword: str = Field(..., description="关键词")
    count: int = Field(..., description="出现次数")
    percentage: float = Field(..., description="百分比")


class StatsResponse(BaseModel):
    """统计报告响应"""
    analysis_id: str = Field(..., description="分析任务ID")
    total_count: int = Field(..., description="总评论数")
    sentiment_stats: List[SentimentStats] = Field(..., description="情感分布")
    keyword_stats: List[KeywordStats] = Field(..., description="关键词分布")
    created_at: datetime = Field(..., description="分析时间")


# =============================================================================
# 历史记录模型
# =============================================================================

class AnalysisHistory(BaseModel):
    """分析历史记录"""
    analysis_id: str = Field(..., description="分析任务ID")
    total_count: int = Field(..., description="总评论数")
    created_at: datetime = Field(..., description="分析时间")
    status: str = Field(..., description="任务状态")


class HistoryResponse(BaseModel):
    """历史记录列表响应"""
    analyses: List[AnalysisHistory] = Field(..., description="分析历史列表")
    total_count: int = Field(..., description="总记录数")
