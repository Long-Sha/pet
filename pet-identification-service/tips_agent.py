"""
养宠Tips Agent — RAG检索 + DeepSeek生成
"""
import os
import logging
from typing import Generator
from openai import OpenAI

from rag_service import get_rag

logger = logging.getLogger(__name__)

DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "sk-d302f0855c52432e829f4e7d78f8570c")
DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"
DEEPSEEK_MODEL = "deepseek-chat"

SYSTEM_PROMPT = """你是一位拥有20年从业经验的资深宠物养护专家。

你会收到从知识库中检索到的养宠小贴士。请根据这些小贴士，为用户整理一份清晰实用的养护指南。

回答要求：
- 用小标题划分结构，小标题格式为：【喂养指南】、【日常护理】、【健康管理】、【运动互动】、【注意事项】等
- 每个小标题独占一行，小标题下方给出2-4条具体建议
- 每条建议另起一行，用"·"开头
- 语言通俗易懂，像朋友聊天一样亲切自然
- 不要使用Markdown格式符号（# * - > ` 等），但可以使用【】和·和emoji
- 各部分之间空一行，保持阅读舒适
- 如果检索结果覆盖不全，可以基于你的专业知识补充
- 末尾添加："⚠️ 以上内容由AI生成，仅供参考。具体养护方案请咨询专业兽医。"
"""


class TipsAgent:
    """养宠Tips Agent"""

    def __init__(self, api_key: str = None):
        self.api_key = api_key or DEEPSEEK_API_KEY
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=DEEPSEEK_BASE_URL
        ) if self.api_key else None

    def generate_tips_stream(self, breed: str, question: str = "") -> Generator[str, None, None]:
        """
        流式生成养宠小贴士
        1. RAG检索知识库
        2. 用DeepSeek整理生成回答
        """
        if not self.client:
            yield "data: 错误：未配置DEEPSEEK_API_KEY\n\n"
            yield "data: [DONE]\n\n"
            return

        # Step 1: RAG检索
        rag = get_rag()
        tips_results = rag.search(breed=breed, query=question)

        # Step 2: 构建上下文
        if tips_results:
            tips_text = "\n".join([
                f"- 【{t['category']}】{t['tip']}" for t in tips_results
            ])
            context = f"知识库检索结果（{breed}）：\n{tips_text}"
        else:
            context = f"未在知识库中找到{breed}的养护贴士，请基于你的专业知识回答。"

        # Step 3: 构建消息
        user_message = f"{context}\n\n"
        if question:
            user_message += f"用户问题：{question}\n请根据以上信息，为{breed}提供针对性的养护建议。"
        else:
            user_message += f"请根据以上信息，为{breed}提供一份全面的养护指南。"

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message}
        ]

        logger.info(f"TipsAgent: breed={breed}, question={question}, tips_count={len(tips_results)}")

        try:
            # Step 4: 流式调用DeepSeek
            stream = self.client.chat.completions.create(
                model=DEEPSEEK_MODEL,
                messages=messages,
                temperature=0.7,
                max_tokens=2048,
                stream=True
            )

            for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    content = content.replace("\n", "{{BR}}")
                    yield f"data: {content}\n\n"

            yield "data: [DONE]\n\n"

        except Exception as e:
            logger.error(f"TipsAgent调用失败: {str(e)}")
            yield f"data: 生成养护小贴士失败：{str(e)}\n\n"
            yield "data: [DONE]\n\n"


# 全局单例
_agent_instance = None


def get_agent() -> TipsAgent:
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = TipsAgent()
    return _agent_instance
