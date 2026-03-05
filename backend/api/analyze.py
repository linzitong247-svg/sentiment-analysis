"""
分析 API 路由
提供评论分析的 RESTful 接口
"""

from fastapi import APIRouter, HTTPException, status, BackgroundTasks
from datetime import datetime
import uuid
from typing import Dict, List
import asyncio

from models.schemas import (
    AnalyzeRequest,
    AnalyzeResponse,
    CommentResult,
    StatsResponse,
    SentimentStats,
    KeywordStats
)
from models.task import TaskCreate, TaskInfo, TaskStatus
from services.analyzer import create_analyzer, StatisticsReporter
from services.task_manager import task_manager
from services.broadcaster import broadcaster
from services.file_parser import parse_file
from services.temp_storage import get_temp_file_path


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
# 关键词查询接口
# =============================================================================

@router.get("/analysis/{analysis_id}/keyword/{keyword}")
async def get_comments_by_keyword(analysis_id: str, keyword: str):
    """
    根据关键词查询相关评论

    - **analysis_id**: 分析任务ID
    - **keyword**: 要查询的关键词
    - 返回包含该关键词的所有评论
    """
    print(f"[Keyword Query] analysis_id={analysis_id}, keyword={keyword}")
    print(f"[Keyword Query] Available keys in storage: {list(analysis_storage.keys())}")

    if analysis_id not in analysis_storage:
        print(f"[Keyword Query] analysis_id not found in storage")
        raise HTTPException(status_code=404, detail="分析任务不存在")

    analysis = analysis_storage[analysis_id]
    results = analysis.get("results", [])
    print(f"[Keyword Query] Found {len(results)} results in analysis")

    # 筛选包含该关键词的评论
    matched_comments = []
    for item in results:
        comment_keywords = item.get("keywords", [])
        if keyword in comment_keywords:
            matched_comments.append({
                "comment": item.get("comment", ""),
                "sentiment": item.get("sentiment", "一般"),
                "keywords": comment_keywords
            })

    return {
        "analysis_id": analysis_id,
        "keyword": keyword,
        "total_count": len(matched_comments),
        "comments": matched_comments
    }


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


# =============================================================================
# 异步分析接口
# =============================================================================

@router.post("/analyze-async", response_model=dict)
async def analyze_comments_async(
    request: TaskCreate,
    background_tasks: BackgroundTasks
):
    """
    异步批量分析评论

    - **comments**: 评论列表（可选）
    - **file_id**: 上传的文件ID（可选）
    - 返回 task_id 用于查询进度和获取结果
    """
    # 验证请求
    if not request.comments and not request.file_id:
        raise HTTPException(status_code=400, detail="必须提供 comments 或 file_id")

    # 获取评论列表
    comments = request.comments or []
    if request.file_id:
        try:
            file_path = get_temp_file_path(request.file_id)
            comments, _ = parse_file(str(file_path))
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"文件解析失败: {str(e)}")

    if not comments:
        raise HTTPException(status_code=400, detail="没有找到可分析的评论")

    # 检查并发限制
    if not task_manager.can_start_task():
        raise HTTPException(status_code=503, detail="服务繁忙，请稍后重试")

    # 创建任务
    task_id = task_manager.create_task(len(comments))

    # 添加后台任务
    background_tasks.add_task(
        run_analysis_task,
        task_id,
        comments
    )

    return {
        "task_id": task_id,
        "status": TaskStatus.PENDING.value,
        "total_items": len(comments)
    }


def run_analysis_task(task_id: str, comments: list):
    """后台执行分析任务"""
    loop = None
    try:
        task_manager.start_task(task_id)

        # 创建分析器
        analyzer = create_analyzer()

        # 执行分析并更新进度
        results = []
        total = len(comments)

        for i, comment in enumerate(comments):
            result = analyzer.client.analyze_comment(comment)
            results.append({
                "comment": comment,
                "sentiment": result.get("sentiment", "一般"),
                "keywords": result.get("keywords", [])
            })

            # 更新进度
            current = i + 1
            task_manager.update_progress(task_id, current)

            # 广播进度
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(
                broadcaster.broadcast_progress(task_id, current, total)
            )
            loop.close()
            loop = None

        # 生成统计
        stats = StatisticsReporter.generate_stats(results)

        # 生成结果ID
        result_id = f"analysis_{task_id}"

        # 存储结果
        analysis_storage[result_id] = {
            "analysis_id": result_id,
            "total_count": total,
            "results": results,
            "stats": stats,
            "created_at": datetime.now(),
            "status": "completed"
        }

        # 标记完成
        task_manager.complete_task(task_id, result_id)

        # 广播完成
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(
            broadcaster.broadcast_completion(task_id, result_id)
        )
        loop.close()

    except Exception as e:
        task_manager.fail_task(task_id, str(e))
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(
                broadcaster.broadcast_error(task_id, str(e))
            )
            loop.close()
        except Exception:
            pass


@router.get("/task/{task_id}", response_model=TaskInfo)
async def get_task_status(task_id: str):
    """
    获取任务状态

    - **task_id**: 任务ID
    """
    task = task_manager.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    return task
