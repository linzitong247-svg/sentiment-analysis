"""
找 Bug 练习 - 5个题目
每个代码片段都有一个bug，请找出并说明原因

答案请在每个题目下方的注释中写出
"""

# =============================================================================
# Bug 1: Pydantic 可变默认值
# =============================================================================

from pydantic import BaseModel, Field
from typing import List

class CommentResult(BaseModel):
    comment: str
    sentiment: str
    keywords: List[str] = Field(default_factory=list)  # 这行有问题吗？

# 问题：如果多次创建实例，keywords 会共享吗？
# 测试代码：
result1 = CommentResult(comment="不错", sentiment="满意")
result2 = CommentResult(comment="很好", sentiment="满意")
result1.keywords.append("测试")
print(result1.keywords)  # ['测试']
print(result2.keywords)  # 期望：[]，实际：？

# 你的答案：
"""
Field中的default_factory参数，默认值是list()，即每次创建实例时，keywords都会被初始化为一个空列表。
result1 result2都是被传入2个参数（comment、sentiment）的CommentResult类实例，
result1后面再被传入1个keywords参数，那么keywords就会被添加一个元素。  
result2的结果就是空列表[]
"""
# =============================================================================
# Bug 2: 路径参数类型不匹配
# =============================================================================

from fastapi import APIRouter, HTTPException

router = APIRouter()
storage = {"123": {"name": "测试"}, "456": {"name": "数据"}}

@router.get("/items/{item_id}")
async def get_item(item_id: int):
    if item_id not in storage:
        raise HTTPException(status_code=404, detail="不存在")
    return storage[item_id]

# 问题：用户访问 /items/123 会怎样？
# 提示：storage 的 key 是什么类型？参数 item_id 是什么类型？
# 测试：GET /items/123

# 你的答案：
"""
先根据item_id: int进行校验，校验通过后没有找到对应id，因为储存的数据中key为str"123"
str，int
测试结果：{"detail":"不存在"}
但是我尝试访问/items/“123”也不行，可能是因为类型友好的关系，传入get_item的时候自动转换为int，但还是找不到对应的id，因为id不变
"""

# =============================================================================
# Bug 3: 异常捕获范围太广
# =============================================================================

@router.post("/analyze")
async def analyze(data: AnalyzeRequest):
    try:
        # 分析逻辑...
        results = analyzer.analyze_batch(data.comments)
        return results
    except Exception as e:
        # 捕获所有异常
        raise HTTPException(status_code=500, detail=f"失败: {e}")

# 问题：如果用户传的参数格式错误（Pydantic校验失败），会返回什么状态码？
# 期望：422（参数错误）
# 实际：？

# 你的答案：
"""
这里没有用到HTTPException
应该要分开捕获，从具体错误到所有错误
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")
"""

# =============================================================================
# Bug 4: 分页参数没有边界检查
# =============================================================================

@router.get("/history")
async def get_history(limit: int = 20, skip: int = 0):
    all_items = list(range(100))  # 假设有100条数据
    return all_items[skip:skip + limit]

# 问题：
# 1. 用户传 skip=-5 会怎样？
# 2. 用户传 limit=999999999 会怎样？
# 3. 应该如何改进？

# 你的答案：
"""
调用Query()进行约束，如：
async def get_history(
                        limit: int = Query(
        default=10,
        ge=1,        # ≥ 1
        le=100       # ≤ 100
        ),
                        skip: int = Query(
        default=10,
        ge=1,        # ≥ 1
        le=100       # ≤ 100
        )
                        ):
"""


# =============================================================================
# Bug 5: 内存存储的 ID 冲突
# =============================================================================

import time

storage = {}

@router.post("/create")
async def create_item(name: str):
    item_id = int(time.time())  # 用时间戳做 ID
    if item_id in storage:
        return {"error": "ID 冲突"}
    storage[item_id] = {"name": name}
    return {"id": item_id, "name": name}

# 问题：如果两个请求同时到达（同一秒内），会发生什么？
# 提示：time.time() 的精度是多少？

# 你的答案：
"""
要精确到毫秒
item_id = int(time.time()*1000) 

"""
#
