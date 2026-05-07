"""
数据库模块

负责：SQLite 数据库的 CRUD 操作
存储：对话记录、用户反馈、评估结果、测验记录、文档元数据
"""
import sqlite3
import json
from datetime import datetime
from src.config import DB_PATH, SQL_CREATE_TABLES


class DatabaseManager:
    """SQLite 数据库管理器"""

    def __init__(self):
        self.db_path = DB_PATH
        self._init_db()

    def _get_connection(self):
        """获取数据库连接"""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        """初始化数据库表"""
        conn = self._get_connection()
        try:
            conn.executescript(SQL_CREATE_TABLES)
            conn.commit()
        finally:
            conn.close()

    # ==================== 对话记录 ====================

    def save_conversation(self, question, answer, context_used="", sources=""):
        """保存一次问答记录"""
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                """INSERT INTO conversations (question, answer, context_used, sources)
                   VALUES (?, ?, ?, ?)""",
                (question, answer, context_used, sources),
            )
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()

    def get_conversations(self, limit=50):
        """获取最近的对话记录"""
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "SELECT * FROM conversations ORDER BY timestamp DESC LIMIT ?",
                (limit,),
            )
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()

    def get_conversation_count(self):
        """获取对话总数"""
        conn = self._get_connection()
        try:
            cursor = conn.execute("SELECT COUNT(*) as cnt FROM conversations")
            return cursor.fetchone()["cnt"]
        finally:
            conn.close()

    # ==================== 反馈 ====================

    def save_feedback(self, conversation_id, rating, comment=""):
        """保存用户反馈"""
        conn = self._get_connection()
        try:
            conn.execute(
                """INSERT INTO feedback (conversation_id, rating, comment)
                   VALUES (?, ?, ?)""",
                (conversation_id, rating, comment),
            )
            conn.commit()
        finally:
            conn.close()

    def get_feedback_stats(self):
        """获取反馈统计（平均分、评分分布）"""
        conn = self._get_connection()
        try:
            cursor = conn.execute("""
                SELECT
                    ROUND(AVG(rating), 2) as avg_rating,
                    COUNT(*) as total_feedback,
                    SUM(CASE WHEN rating >= 4 THEN 1 ELSE 0 END) as positive_count,
                    SUM(CASE WHEN rating <= 2 THEN 1 ELSE 0 END) as negative_count
                FROM feedback
            """)
            return dict(cursor.fetchone())
        finally:
            conn.close()

    def get_feedback_list(self, limit=20):
        """获取反馈列表"""
        conn = self._get_connection()
        try:
            cursor = conn.execute("""
                SELECT f.*, c.question
                FROM feedback f
                JOIN conversations c ON f.conversation_id = c.id
                ORDER BY f.timestamp DESC
                LIMIT ?
            """, (limit,))
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()

    # ==================== 评估 ====================

    def save_evaluation(self, conversation_id, relevance, faithfulness, completeness, overall, reason=""):
        """保存自动评估结果"""
        conn = self._get_connection()
        try:
            conn.execute(
                """INSERT INTO evaluations
                   (conversation_id, relevance_score, faithfulness_score,
                    completeness_score, overall_score, reason)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (conversation_id, relevance, faithfulness, completeness, overall, reason),
            )
            conn.commit()
        finally:
            conn.close()

    def get_evaluation_stats(self):
        """获取评估统计"""
        conn = self._get_connection()
        try:
            cursor = conn.execute("""
                SELECT
                    ROUND(AVG(overall_score), 2) as avg_overall,
                    ROUND(AVG(relevance_score), 2) as avg_relevance,
                    ROUND(AVG(faithfulness_score), 2) as avg_faithfulness,
                    ROUND(AVG(completeness_score), 2) as avg_completeness,
                    COUNT(*) as total_evaluations
                FROM evaluations
            """)
            return dict(cursor.fetchone())
        finally:
            conn.close()

    def get_recent_evaluations(self, limit=20):
        """获取最近的评估结果"""
        conn = self._get_connection()
        try:
            cursor = conn.execute("""
                SELECT e.*, c.question
                FROM evaluations e
                JOIN conversations c ON e.conversation_id = c.id
                ORDER BY e.timestamp DESC
                LIMIT ?
            """, (limit,))
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()

    # ==================== 测验 ====================

    def save_quiz_result(self, question, correct_answer, user_answer, is_correct, topic, quiz_type):
        """保存测验结果"""
        conn = self._get_connection()
        try:
            conn.execute(
                """INSERT INTO quiz_records
                   (question, correct_answer, user_answer, is_correct, topic, quiz_type)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (question, correct_answer, user_answer, is_correct, topic, quiz_type),
            )
            conn.commit()
        finally:
            conn.close()

    def get_quiz_stats(self):
        """获取测验统计"""
        conn = self._get_connection()
        try:
            cursor = conn.execute("""
                SELECT
                    COUNT(*) as total_quiz,
                    ROUND(AVG(is_correct) * 100, 1) as accuracy,
                    SUM(is_correct) as correct_count,
                    SUM(1 - is_correct) as wrong_count
                FROM quiz_records
            """)
            return dict(cursor.fetchone())
        finally:
            conn.close()

    # ==================== 文档元数据 ====================

    def save_document(self, filename, chunk_count):
        """保存文档记录"""
        conn = self._get_connection()
        try:
            conn.execute(
                "INSERT INTO documents (filename, chunk_count) VALUES (?, ?)",
                (filename, chunk_count),
            )
            conn.commit()
        finally:
            conn.close()

    def get_documents(self):
        """获取所有文档记录"""
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "SELECT * FROM documents ORDER BY upload_time DESC"
            )
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()

    def delete_document(self, doc_id):
        """删除文档记录"""
        conn = self._get_connection()
        try:
            conn.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
            conn.commit()
        finally:
            conn.close()

    # ==================== 综合查询 ====================

    def get_dashboard_stats(self):
        """获取看板综合统计数据"""
        conn = self._get_connection()
        try:
            cursor = conn.execute("""
                SELECT
                    (SELECT COUNT(*) FROM conversations) as total_qa,
                    (SELECT COUNT(*) FROM documents) as total_docs,
                    (SELECT COUNT(*) FROM quiz_records) as total_quiz,
                    (SELECT ROUND(AVG(rating), 2) FROM feedback) as avg_rating,
                    COALESCE(
                        (SELECT ROUND(AVG(overall_score), 2) FROM evaluations),
                        0
                    ) as avg_eval_score
            """)
            return dict(cursor.fetchone())
        finally:
            conn.close()

    def get_daily_qa_counts(self, days=7):
        """获取最近 N 天的问答数量（用于趋势图）"""
        conn = self._get_connection()
        try:
            cursor = conn.execute("""
                SELECT DATE(timestamp) as date, COUNT(*) as count
                FROM conversations
                WHERE timestamp >= DATE('now', ?)
                GROUP BY DATE(timestamp)
                ORDER BY date
            """, (f"-{days} days",))
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()
