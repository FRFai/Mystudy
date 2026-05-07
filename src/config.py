"""
SmartTA 配置模块
"""
import os
from pathlib import Path

# ====== 项目路径 ======
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CHROMA_DIR = DATA_DIR / "chroma"
DB_PATH = DATA_DIR / "smartta.db"
SAMPLE_DATA_DIR = BASE_DIR / "sample_data"

# 自动创建目录
DATA_DIR.mkdir(parents=True, exist_ok=True)
CHROMA_DIR.mkdir(parents=True, exist_ok=True)

# ====== DeepSeek API 配置 ======
# 优先级：环境变量 > 默认值
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_API_URL = "https://api.deepseek.com/chat/completions"
DEEPSEEK_MODEL = "deepseek-chat"

# ====== RAG 参数 ======
CHUNK_SIZE = 500        # 文档分块大小（字符数）
CHUNK_OVERLAP = 50      # 块之间重叠字符数
RETRIEVAL_K = 3         # 检索返回的文档块数量

# ====== Embedding 模型 ======
EMBEDDING_MODEL = str(BASE_DIR / "models" / "all-MiniLM-L6-v2")

# ====== 数据库表结构 ======
SQL_CREATE_TABLES = """
CREATE TABLE IF NOT EXISTS conversations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    context_used TEXT,
    sources TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id INTEGER,
    rating INTEGER CHECK(rating >= 1 AND rating <= 5),
    comment TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (conversation_id) REFERENCES conversations(id)
);

CREATE TABLE IF NOT EXISTS evaluations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id INTEGER,
    relevance_score REAL,
    faithfulness_score REAL,
    completeness_score REAL,
    overall_score REAL,
    reason TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (conversation_id) REFERENCES conversations(id)
);

CREATE TABLE IF NOT EXISTS quiz_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question TEXT NOT NULL,
    correct_answer TEXT NOT NULL,
    user_answer TEXT,
    is_correct INTEGER,
    topic TEXT,
    quiz_type TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT NOT NULL,
    chunk_count INTEGER DEFAULT 0,
    upload_time DATETIME DEFAULT CURRENT_TIMESTAMP
);
"""
