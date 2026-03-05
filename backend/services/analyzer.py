"""
评论分析服务
复用 voice_of_customer.py 的核心分析逻辑
"""

import os
import json
from dataclasses import dataclass
from typing import List, Dict, Any
from dotenv import load_dotenv
from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
import pandas as pd


# =============================================================================
# 配置管理
# =============================================================================

@dataclass
class APIConfig:
    """API 配置参数"""
    base_url: str = "https://api.deepseek.com"
    api_key: str = ""
    model: str = "deepseek-chat"
    max_retries: int = 3
    timeout: int = 30

    def __post_init__(self):
        """如果未提供 API key，从环境变量加载"""
        if not self.api_key:
            load_dotenv()
            self.api_key = os.getenv("DEEPSEEK_API_KEY", "")
            if not self.api_key:
                raise ValueError("未在环境变量中找到 DEEPSEEK_API_KEY")


# =============================================================================
# DeepSeek API 客户端
# =============================================================================

class DeepSeekClient:
    """与 DeepSeek API 交互的客户端"""

    def __init__(self, config: APIConfig):
        """使用配置初始化客户端"""
        self.config = config
        self.client = OpenAI(
            api_key=config.api_key,
            base_url=config.base_url,
            timeout=config.timeout
        )

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((ConnectionError, TimeoutError)),
        reraise=True
    )
    def analyze_comment(self, comment: str) -> Dict[str, Any]:
        """分析单条评论的情感和关键词

        Args:
            comment: 要分析的评论文本

        Returns:
            包含 'sentiment' 和 'keywords' 的字典
        """
        prompt = f"""逐条分析以下客户评论并以 JSON 格式返回：

评论：{comment}

请提供：
1. sentiment: 该条评论的情感类别，取值之一 ["非常满意", "一般", "不满意"]
2. keywords: 该条评论中提到最多 3 个关键词（JSON 数组格式）

请只返回符合以下格式的有效 JSON：
{{"sentiment": "...", "keywords": ["...", "...", "..."]}}"""

        try:
            response = self.client.chat.completions.create(
                model=self.config.model,
                messages=[
                    {"role": "system", "content": "你是一个客户反馈分析助手，请始终只返回有效的 JSON 格式"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )

            content = response.choices[0].message.content.strip()

            # 如果存在 markdown 代码块标记，将其移除
            if content.startswith("```"):
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
                content = content.strip()

            result = json.loads(content)

            # 验证并修正响应结构
            sentiment = result.get("sentiment", "一般")

            # 确保 sentiment 是有效值
            valid_sentiments = ["非常满意", "一般", "不满意"]
            if sentiment not in valid_sentiments:
                sentiment = "一般"

            # 确保 keywords 是列表
            keywords = result.get("keywords", [])
            if not isinstance(keywords, list):
                if isinstance(keywords, str):
                    keywords = [keywords]
                else:
                    keywords = []

            return {"sentiment": sentiment, "keywords": keywords}

        except json.JSONDecodeError as e:
            print(f"警告：无法将 API 响应解析为 JSON：{e}")
            return {"sentiment": "一般", "keywords": []}
        except Exception as e:
            print(f"分析评论时出错：{e}")
            return {"sentiment": "一般", "keywords": []}


# =============================================================================
# 批量分析器
# =============================================================================

class CommentAnalyzer:
    """分析评论并汇总结果"""

    def __init__(self, client: DeepSeekClient):
        """使用 API 客户端初始化分析器"""
        self.client = client

    def analyze_batch(self, comments: List[str]) -> List[Dict[str, Any]]:
        """批量分析评论

        Args:
            comments: 评论字符串列表

        Returns:
            分析结果列表
        """
        results = []
        comments_list = list(comments)  # 创建副本，避免修改原始列表
        num = len(comments_list)

        for i in range(len(comments_list) - 1, -1, -1):
            print(f"正在处理第 {num - i}/{num} 条评论...")

            try:
                result = self.client.analyze_comment(comments_list[i])
                results.append({
                    "comment": comments_list[i],
                    "sentiment": result.get("sentiment", "一般"),
                    "keywords": result.get("keywords", [])
                })

            except Exception as e:
                print(f"处理评论失败：{e}")
                continue

        return results


# =============================================================================
# 统计报告生成器
# =============================================================================

class StatisticsReporter:
    """根据分析结果生成统计报告"""

    @staticmethod
    def generate_stats(results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """根据分析结果生成统计数据

        Args:
            results: 分析结果列表

        Returns:
            包含情感和关键词统计的字典
        """
        if not results:
            return {
                "sentiment_stats": [],
                "keyword_stats": []
            }

        # 创建 DataFrame
        df = pd.DataFrame(results)

        # 情感分布统计
        sentiment_counts = df["sentiment"].value_counts()
        sentiment_percentages = (sentiment_counts / len(df) * 100).round(2)

        sentiment_stats = []
        for sentiment, count in sentiment_counts.items():
            sentiment_stats.append({
                "sentiment": sentiment,
                "count": int(count),
                "percentage": float(sentiment_percentages[sentiment])
            })

        # 关键词提取
        all_keywords = []
        for keywords in df["keywords"]:
            all_keywords.extend(keywords)

        keyword_stats = []
        if all_keywords:
            keyword_series = pd.Series(all_keywords)
            keyword_counts = keyword_series.value_counts()
            keyword_percentages = (keyword_counts / len(df) * 100).round(2)

            for i, (keyword, count) in enumerate(keyword_counts.items()):
                if i >= 5:  # 只显示前 5 个关键词
                    break
                keyword_stats.append({
                    "keyword": keyword,
                    "count": int(count),
                    "percentage": float(keyword_percentages[keyword])
                })

        return {
            "sentiment_stats": sentiment_stats,
            "keyword_stats": keyword_stats
        }


# =============================================================================
# 便捷函数
# =============================================================================

def create_analyzer() -> CommentAnalyzer:
    """创建配置好的分析器实例"""
    config = APIConfig()
    client = DeepSeekClient(config)
    return CommentAnalyzer(client)
"""
作用：这是一个工厂函数，简化了分析器的创建流程。

  流程：
  create_analyzer()
      │
      ├── 1. 创建 APIConfig()  → 加载配置（API密钥等）                                                                  
      │
      ├── 2. 创建 DeepSeekClient(config)  → 用配置初始化客户端                                                          
      │
      └── 3. 返回 CommentAnalyzer(client)  → 返回可用的分析器                                                           

  为什么需要这个函数？

  没有它的话，在 api/analyze.py 中每次都要这样写：

  # 手动创建（繁琐）
  config = APIConfig()
  client = DeepSeekClient(config)
  analyzer = CommentAnalyzer(client)
  results = analyzer.analyze_batch(...)

  有了它之后，一行搞定：

  # 工厂函数（简洁）
  analyzer = create_analyzer()
  results = analyzer.analyze_batch(...)

  这就是工厂模式的好处：把复杂的创建过程封装起来，对外只暴露一个简单的接口。
"""