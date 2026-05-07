"""
评估模块

负责：使用 LLM-as-judge 方法自动评估回答质量
三个维度：相关性、忠实性、完整性
"""
import json
import requests
from src.config import DEEPSEEK_API_KEY, DEEPSEEK_API_URL, DEEPSEEK_MODEL


class Evaluator:
    """回答质量评估器 - 使用 LLM-as-judge 方法"""

    def __init__(self, api_key=None):
        self.api_key = api_key or DEEPSEEK_API_KEY

    def is_ready(self):
        return bool(self.api_key)

    def evaluate(self, question, answer, context):
        """
        评估回答质量

        参数:
            question: 原始问题
            answer: AI 生成的回答
            context: 检索到的参考资料

        返回:
            dict: {
                "relevance": float,      # 相关性评分 0-5
                "faithfulness": float,   # 忠实性评分 0-5
                "completeness": float,   # 完整性评分 0-5
                "overall": float,        # 综合评分 0-5
                "reason": str            # 评估理由
            }
        """
        if not self.api_key:
            return self._default_scores()

        judge_prompt = f"""你是一位专业的 AI 回答质量评估师。请从以下三个维度对 AI 助教的回答进行评分（1-5分），并给出简短理由。

【学生问题】
{question}

【参考资料（课程内容）】
{context[:1500]}

【AI 回答】
{answer}

评分标准：
1. 相关性（Relevance）：回答是否切题，是否直接回应了学生的问题
2. 忠实性（Faithfulness）：回答是否基于参考资料，有没有编造或歪曲内容（如果资料中没有相关内容但AI明确说明了"资料中没有"，则此项应给高分）
3. 完整性（Completeness）：回答是否全面覆盖了问题的要点

请只输出以下 JSON 格式，不要输出其他内容：
{{
    "relevance": 分数,
    "faithfulness": 分数,
    "completeness": 分数,
    "overall": 综合分数,
    "reason": "简短评估理由（20字以内）"
}}"""

        messages = [
            {"role": "system", "content": "你是一名严格的 AI 回答质量评估师。"},
            {"role": "user", "content": judge_prompt},
        ]

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": DEEPSEEK_MODEL,
            "messages": messages,
            "temperature": 0.1,  # 低温度，保证评估一致性
            "max_tokens": 500,
        }

        try:
            response = requests.post(
                DEEPSEEK_API_URL, headers=headers, json=payload, timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                content = result["choices"][0]["message"]["content"].strip()
                # 清理可能的 markdown 标记
                if content.startswith("```"):
                    lines = content.split("\n")
                    lines = [l for l in lines if not l.startswith("```")]
                    content = "\n".join(lines)
                scores = json.loads(content)
                return {
                    "relevance": float(scores.get("relevance", 3)),
                    "faithfulness": float(scores.get("faithfulness", 3)),
                    "completeness": float(scores.get("completeness", 3)),
                    "overall": float(scores.get("overall", 3)),
                    "reason": scores.get("reason", ""),
                }
            else:
                return self._default_scores()
        except Exception:
            return self._default_scores()

    def _default_scores(self):
        """评估失败时的默认评分"""
        return {
            "relevance": 3.0,
            "faithfulness": 3.0,
            "completeness": 3.0,
            "overall": 3.0,
            "reason": "评估暂不可用（API 未配置或调用失败）",
        }
