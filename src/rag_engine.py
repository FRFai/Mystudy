"""
RAG 引擎模块

负责：核心 RAG 问答逻辑、调用 DeepSeek API、生成测验题目
"""
import json
import requests
from src.config import DEEPSEEK_API_KEY, DEEPSEEK_API_URL, DEEPSEEK_MODEL


class RAGEngine:
    """RAG 问答引擎"""

    def __init__(self, api_key=None):
        self.api_key = api_key or DEEPSEEK_API_KEY
        self.api_url = DEEPSEEK_API_URL

    def is_ready(self):
        """检查引擎是否就绪（API Key 是否已配置）"""
        return bool(self.api_key)

    # ==================== 核心调用 ====================

    def _call_deepseek(self, messages, temperature=0.7, max_tokens=2000):
        """
        调用 DeepSeek API

        参数:
            messages: 消息列表 [{"role": "...", "content": "..."}]
            temperature: 温度参数 0-1
            max_tokens: 最大输出 token 数

        返回:
            str: 模型回复内容
        """
        if not self.api_key:
            raise ValueError("API Key 未配置，请在侧边栏设置")

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": DEEPSEEK_MODEL,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        response = requests.post(self.api_url, headers=headers, json=payload, timeout=60)

        if response.status_code == 200:
            result = response.json()
            return result["choices"][0]["message"]["content"]
        else:
            error_msg = f"API 调用失败 (HTTP {response.status_code})"
            try:
                error_detail = response.json()
                error_msg += f": {error_detail}"
            except Exception:
                error_msg += f": {response.text[:200]}"
            raise RuntimeError(error_msg)

    # ==================== RAG 问答 ====================

    def ask_with_context(self, question, search_results):
        """
        基于检索到的资料回答问题（RAG 核心流程）

        流程：
        1. 将检索到的文档块拼接为上下文
        2. 构建 prompt，要求模型基于资料回答
        3. 调用 DeepSeek API
        4. 返回回答和来源信息

        参数:
            question: 用户问题
            search_results: ChromaDB 检索结果字典

        返回:
            dict: {"answer": str, "sources": [str], "context_used": str}
        """
        # 提取检索结果
        docs = search_results.get("documents", [[]])[0]
        metadatas = search_results.get("metadatas", [[]])[0]

        if not docs:
            return {
                "answer": "⚠️ 课程资料库中没有找到相关内容。请先上传课程资料。",
                "sources": [],
                "context_used": "",
            }

        # 拼接上下文
        context_parts = []
        sources = set()
        for i, (doc, meta) in enumerate(zip(docs, metadatas)):
            source = meta.get("source", "未知来源") if meta else "未知来源"
            context_parts.append(f"[资料 {i+1}]:\n{doc}")
            sources.add(source.replace("d:\\AI Agent Intern\\sample_data\\", "").replace("d:\\AI Agent Intern\\data\\", ""))

        context = "\n\n".join(context_parts)

        # 构建 RAG prompt
        system_prompt = """你是 SmartTA 智能教学助手，一个基于课程资料回答问题的 AI 助教。

回答规则：
1. 严格基于提供的课程资料回答问题
2. 如果资料中没有相关信息，请明确说"资料中没有找到相关内容"
3. 用中文回答，语言清晰、结构完整
4. 涉及代码时，使用代码块标注
5. 回答末尾标注参考了哪些资料"""

        user_prompt = f"""【课程资料】
{context}

【学生问题】
{question}

请基于以上课程资料回答学生的提问。"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        try:
            answer = self._call_deepseek(messages, temperature=0.3)
        except Exception as e:
            answer = f"❌ 生成回答时出错: {str(e)}"

        return {
            "answer": answer,
            "sources": list(sources),
            "context_used": context,
        }

    # ==================== 生成测验题目 ====================

    def generate_quiz(self, context, quiz_type="选择题", count=3):
        """
        基于课程资料生成测验题目

        参数:
            context: 课程资料文本
            quiz_type: 题目类型（选择题/填空题/简答题）
            count: 生成题目数量

        返回:
            list: 题目列表
        """
        system_prompt = f"""你是 SmartTA 的出题老师，负责基于课程资料生成高质量的{quiz_type}。

要求：
1. 题目应考察对关键知识点的理解
2. 答案必须准确，基于资料内容
3. 题目难度适中

输出格式要求（只输出 JSON 数组，不要其他内容）：
对于选择题：
[
  {{
    "type": "选择题",
    "question": "题目内容",
    "options": ["A. xxx", "B. xxx", "C. xxx", "D. xxx"],
    "answer": "A",
    "explanation": "解析"
  }}
]

对于填空题：
[
  {{
    "type": "填空题",
    "question": "题目内容（用____表示填空位置）",
    "answer": "正确答案",
    "explanation": "解析"
  }}
]

对于简答题：
[
  {{
    "type": "简答题",
    "question": "题目内容",
    "answer": "参考答案要点",
    "explanation": "评分标准"
  }}
]"""

        user_prompt = f"""请基于以下课程资料，生成 {count} 道{quiz_type}：

{context[:2000]}"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        try:
            response = self._call_deepseek(messages, temperature=0.5, max_tokens=3000)
            # 尝试解析 JSON
            response = response.strip()
            # 清理 markdown 代码块标记
            if response.startswith("```"):
                lines = response.split("\n")
                lines = [l for l in lines if not l.startswith("```")]
                response = "\n".join(lines)
            questions = json.loads(response)
            if isinstance(questions, list):
                return questions
            return []
        except (json.JSONDecodeError, Exception) as e:
            return [{
                "type": quiz_type,
                "question": f"生成题目时出错: {str(e)}",
                "answer": "",
                "explanation": "",
            }]

    # ==================== 学习建议 ====================

    def get_learning_advice(self, question, history_summary=""):
        """
        根据学生的问题和表现给出学习建议

        参数:
            question: 学生的问题或困惑
            history_summary: 学习历史摘要

        返回:
            str: 学习建议
        """
        system_prompt = """你是 SmartTA 学习规划师，为学生提供个性化学习建议。
分析学生的问题，结合学习历史，给出具体可操作的学习建议。"""

        user_prompt = f"""学生问题/困惑：{question}
学习历史：{history_summary or "暂无"}

请给出针对性的学习建议（200字以内）："""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        try:
            return self._call_deepseek(messages, temperature=0.7, max_tokens=1000)
        except Exception as e:
            return f"生成建议时出错: {str(e)}"
