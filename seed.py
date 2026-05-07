"""
SmartTA 初始化脚本

功能：创建数据库、导入示例课程资料到向量库
在首次运行前执行一次即可
"""
import sys
from pathlib import Path

# 将项目根目录加入 Python 路径
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from src.database import DatabaseManager
from src.document_loader import load_file, get_chunk_stats
from src.vector_store import VectorStoreManager
from src.config import SAMPLE_DATA_DIR


def seed():
    """初始化 SmartTA 的示例数据"""
    print("=" * 50)
    print("  SmartTA 智能教学助手 - 数据初始化")
    print("=" * 50)

    # 1. 初始化数据库
    print("\n[1/4] 初始化数据库...")
    db = DatabaseManager()
    print(f"  [OK] 数据库已就绪: {db.db_path}")

    # 2. 加载示例文档
    print("\n[2/4] 加载示例课程资料...")
    sample_file = SAMPLE_DATA_DIR / "python_basics.md"
    if not sample_file.exists():
        print(f"  [ERROR] 示例文件不存在: {sample_file}")
        return

    chunks = load_file(sample_file)
    stats = get_chunk_stats(chunks)
    print(f"  [OK] 文档已分割: {stats['total_chunks']} 个文本块, "
          f"共 {stats['total_chars']} 字符")
    print(f"     平均每块 {stats['avg_chunk_size']} 字符")

    # 3. 存入向量数据库
    print("\n[3/4] 存入向量数据库...")
    vs = VectorStoreManager()
    vs.delete_all()  # 先清空，避免重复
    vs.add_documents(chunks)
    count = vs.count()
    print(f"  [OK] 向量库已就绪: {count} 个文档块， "
          f"检索模型: all-MiniLM-L6-v2")

    # 4. 记录文档到数据库
    print("\n[4/4] 记录文档信息...")
    db.save_document("sample_data/python_basics.md", stats["total_chunks"])
    print(f"  [OK] 文档记录已保存")

    print("\n" + "=" * 50)
    print("  [DONE] 初始化完成！可以启动应用了")
    print("  运行: streamlit run src/app.py")
    print("=" * 50)


if __name__ == "__main__":
    seed()
