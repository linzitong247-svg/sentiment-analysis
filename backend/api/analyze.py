"""
分析 API 路由
提供评论分析的 RESTful 接口
"""

from fastapi import APIRouter, HTTPException, status
from datetime import datetime
import uuid
from typing import Dict, List

from models.schemas import (
    AnalyzeRequest,
    AnalyzeResponse,
    CommentResult,
    StatsResponse,
    SentimentStats,
    KeywordStats
)
from services.analyzer import create_analyzer, StatisticsReporter


# 创建路由器
router = APIRouter(prefix="/api", tags=["分析"])

# 内存存储（生产环境应使用数据库）
analysis_storage: Dict[str, dict] = {}


# =============================================================================
# 核心分析接口
# =============================================================================

@router.post("/analyze", response_model=AnalyzeResponse, status_code=status.HTTP_201_CREATED)
async def analyze_comments(request: AnalyzeRequest):
    """
    批量分析评论的情感和关键词

    - **comments**: 评论列表，至少包含一条评论
    - 返回分析任务ID和每条评论的分析结果
    """
    try:
        # 生成分析任务ID
        analysis_id = f"analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"

        # 创建分析器并执行分析
        analyzer = create_analyzer()
        results = analyzer.analyze_batch(request.comments)

        # 转换为响应模型
        comment_results = [
            CommentResult(
                comment=r["comment"],
                sentiment=r["sentiment"],
                keywords=r["keywords"]
            )
            for r in results
        ]

        # 生成统计数据
        stats = StatisticsReporter.generate_stats(results)

        # 存储分析结果
        analysis_storage[analysis_id] = {
            "analysis_id": analysis_id,
            "total_count": len(request.comments),
            "results": results,
            "stats": stats,
            "created_at": datetime.now(),
            "status": "completed"
        }

        return AnalyzeResponse(
            analysis_id=analysis_id,
            total_count=len(request.comments),
            results=comment_results,
            status="completed"
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")


# =============================================================================
# 统计报告接口
# =============================================================================

@router.get("/stats/{analysis_id}", response_model=StatsResponse)
async def get_analysis_stats(analysis_id: str):
    """
    获取指定分析任务的统计报告

    - **analysis_id**: 分析任务ID
    - 返回情感分布和关键词分布统计
    """
    if analysis_id not in analysis_storage:
        raise HTTPException(status_code=404, detail="分析任务不存在")

    analysis = analysis_storage[analysis_id]
    stats = analysis["stats"]

    # 转换为响应模型
    sentiment_stats = [
        SentimentStats(**s) for s in stats["sentiment_stats"]
    ]
    keyword_stats = [
        KeywordStats(**k) for k in stats["keyword_stats"]
    ]

    return StatsResponse(
        analysis_id=analysis_id,
        total_count=analysis["total_count"],
        sentiment_stats=sentiment_stats,
        keyword_stats=keyword_stats,
        created_at=analysis["created_at"]
    )


# =============================================================================
# 历史记录接口
# =============================================================================

@router.get("/history")
async def get_analysis_history(limit: int = 20, skip: int = 0):
    """
    获取分析历史记录列表

    - **limit**: 返回记录数量限制，默认20条
    - **skip**: 跳过的记录数，用于分页
    """
    # 按时间倒序排序
    all_analyses = sorted(
        analysis_storage.values(),
        key=lambda x: x["created_at"],
        reverse=True
    )

    # 分页
    paginated = all_analyses[skip:skip + limit]

    return {
        "analyses": [
            {
                "analysis_id": a["analysis_id"],
                "total_count": a["total_count"],
                "created_at": a["created_at"],
                "status": a["status"]
            }
            for a in paginated
        ],
        "total_count": len(analysis_storage)
    }


# =============================================================================
# 健康检查接口
# =============================================================================

@router.get("/health")
async def health_check():
    """健康检查接口"""
    return {
        "status": "healthy",
        "service": "评论情感分析 API",
        "version": "1.0.0"
    }
