"""
解析 养宠知识.text → 结构化数据，并构建RAG知识库
"""
import json
import os
import re
import logging
import numpy as np
from typing import List, Dict, Optional
from openai import OpenAI

logger = logging.getLogger(__name__)

# 模型输出名 → 文档中的品种名 映射
BREED_NAME_MAP = {
    "孟加拉豹猫": "孟加拉猫",
    "斯芬克斯猫": "斯芬克斯无毛猫",
    "美国比特犬": "美国比特斗牛梗",
    "英国塞特犬": "英国雪达犬",
    "莱昂贝格犬": "莱昂伯格犬",
    "迷你品犬": "迷你杜宾",
    "斯塔福德郡斗牛梗": "斯塔福郡斗牛梗",
}

# DashScope embedding 配置
DASHSCOPE_API_KEY = os.environ.get("DASHSCOPE_API_KEY", "")
EMBEDDING_MODEL = "text-embedding-v4"


def parse_tips_text(filepath: str) -> List[Dict]:
    """解析养宠知识.text，返回结构化记录列表"""
    with open(filepath, "r", encoding="utf-8") as f:
        text = f.read()

    records = []
    current_breed = None
    current_pet_type = None

    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue

        # 跳过大标题
        if line.startswith("多品种宠物养护") or line.startswith("一、") or line.startswith("二、"):
            if "猫咪" in line:
                current_pet_type = "猫"
            elif "狗狗" in line:
                current_pet_type = "狗"
            continue

        # 匹配品种名: "1. 阿比西尼亚猫" 或 "12. 斯芬克斯无毛猫"
        breed_match = re.match(r"^\d+\.\s*(.+)$", line)
        if breed_match:
            current_breed = breed_match.group(1).strip()
            continue

        # 匹配tips条目: "· 运动需求：..." 或 "·  运动需求：..."
        tip_match = re.match(r"^·\s*(.+)$", line)
        if tip_match and current_breed:
            tip_text = tip_match.group(1).strip()
            # 提取类别（冒号前的部分）
            category = tip_text.split("：")[0] if "：" in tip_text else tip_text.split(":")[0] if ":" in tip_text else "其他"

            records.append({
                "breed": current_breed,
                "pet_type": current_pet_type or "未知",
                "category": category,
                "tip": tip_text
            })

    logger.info(f"解析完成：共 {len(records)} 条记录，{len(set(r['breed'] for r in records))} 个品种")
    return records


def build_breed_index(records: List[Dict]) -> Dict:
    """构建品种索引：{model_breed_name: [records]}"""
    index = {}
    for r in records:
        breed = r["breed"]
        if breed not in index:
            index[breed] = []
        index[breed].append(r)

    # 建立反向映射：文档名 → 模型名
    reverse_map = {v: k for k, v in BREED_NAME_MAP.items()}

    # 为模型输出名创建别名
    for model_name, doc_name in BREED_NAME_MAP.items():
        if doc_name in index:
            index[model_name] = index[doc_name]

    return index


class PetTipsRAG:
    """养宠Tips RAG知识库"""

    def __init__(self, tips_file: str, api_key: str = None):
        self.api_key = api_key or DASHSCOPE_API_KEY
        self.client = OpenAI(
            api_key=self.api_key,
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
        ) if self.api_key else None

        # 解析数据
        self.records = parse_tips_text(tips_file)
        self.breed_index = build_breed_index(self.records)

        # 向量相关
        self.embeddings = None  # shape: (N, dim)
        self.is_loaded = False

    def build_embeddings(self):
        """为所有记录生成embedding向量"""
        if not self.client:
            logger.warning("未配置DASHSCOPE_API_KEY，使用关键词匹配模式")
            self.is_loaded = True
            return

        logger.info(f"正在为 {len(self.records)} 条记录生成向量...")
        texts = [r["tip"] for r in self.records]
        embeddings = []

        # 批量调用，每批最多6条
        batch_size = 6
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            try:
                resp = self.client.embeddings.create(
                    model=EMBEDDING_MODEL,
                    input=batch
                )
                for item in resp.data:
                    embeddings.append(item.embedding)
                logger.info(f"  进度: {min(i + batch_size, len(texts))}/{len(texts)}")
            except Exception as e:
                logger.error(f"Embedding生成失败 (batch {i}): {e}")
                # 用零向量占位
                dim = 1024
                for _ in batch:
                    embeddings.append([0.0] * dim)

        self.embeddings = np.array(embeddings, dtype=np.float32)
        self.is_loaded = True
        logger.info(f"向量生成完成，shape: {self.embeddings.shape}")

    def search(self, breed: str, query: str = "", top_k: int = 5) -> List[Dict]:
        """
        检索养宠Tips
        - breed: 品种名（模型输出名称）
        - query: 用户问题（可选，用于语义匹配）
        - top_k: 返回条数
        """
        # 品种名映射
        doc_breed = BREED_NAME_MAP.get(breed, breed)

        # 获取该品种的所有记录
        breed_records = self.breed_index.get(doc_breed, [])
        if not breed_records:
            # 模糊匹配
            for b in self.breed_index:
                if doc_breed in b or b in doc_breed:
                    breed_records = self.breed_index[b]
                    break

        if not breed_records:
            return []

        # 如果有embedding且有query，做语义搜索
        if self.embeddings is not None and query and self.client:
            try:
                query_resp = self.client.embeddings.create(
                    model=EMBEDDING_MODEL,
                    input=[query]
                )
                query_vec = np.array(query_resp.data[0].embedding, dtype=np.float32)

                # 找到该品种记录在全局embeddings中的索引
                breed_indices = []
                for i, r in enumerate(self.records):
                    if r["breed"] == doc_breed:
                        breed_indices.append(i)

                if breed_indices:
                    # 计算相似度
                    breed_embs = self.embeddings[breed_indices]
                    scores = np.dot(breed_embs, query_vec) / (
                        np.linalg.norm(breed_embs, axis=1) * np.linalg.norm(query_vec) + 1e-8
                    )
                    # 按分数排序取top_k
                    sorted_idx = np.argsort(scores)[::-1][:top_k]
                    results = []
                    for idx in sorted_idx:
                        r = breed_records[idx]
                        results.append({
                            "breed": breed,
                            "category": r["category"],
                            "tip": r["tip"],
                            "score": float(scores[idx])
                        })
                    return results
            except Exception as e:
                logger.error(f"语义搜索失败: {e}，回退到关键词匹配")

        # 无embedding或无query时：关键词匹配或返回全部
        if query:
            # 简单关键词匹配
            keywords = query.replace("怎么", "").replace("如何", "").replace("？", "").replace("?", "")
            scored = []
            for r in breed_records:
                score = 0
                for kw in keywords:
                    if kw in r["tip"] or kw in r["category"]:
                        score += 1
                scored.append((score, r))
            scored.sort(key=lambda x: x[0], reverse=True)
            results = [{"breed": breed, "category": s[1]["category"], "tip": s[1]["tip"], "score": float(s[0])} for s in scored[:top_k]]
        else:
            results = [{"breed": breed, "category": r["category"], "tip": r["tip"], "score": 1.0} for r in breed_records[:top_k]]

        return results


# 全局单例
_rag_instance: Optional[PetTipsRAG] = None


def get_rag() -> PetTipsRAG:
    global _rag_instance
    if _rag_instance is None:
        tips_file = os.path.join(os.path.dirname(__file__), "..", "养宠知识.text")
        if not os.path.exists(tips_file):
            tips_file = os.path.join(os.path.dirname(__file__), "养宠知识.text")
        if not os.path.exists(tips_file):
            tips_file = os.environ.get("TIPS_FILE", "养宠知识.text")

        _rag_instance = PetTipsRAG(tips_file)
        _rag_instance.build_embeddings()
    return _rag_instance
