"""
文档加载与分块模块

负责：读取课程资料文件，将其分割成适合向量化的文本块
"""
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader
from src.config import CHUNK_SIZE, CHUNK_OVERLAP


def load_file(file_path):
    """
    加载单个文件并分割成文本块

    参数:
        file_path: 文件路径 (str 或 Path)

    返回:
        chunks: LangChain Document 对象列表
    """
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"文件不存在: {file_path}")

    # 根据文件类型选择加载方式
    suffix = file_path.suffix.lower()
    if suffix in [".txt", ".md", ".py", ".js", ".html", ".csv"]:
        loader = TextLoader(str(file_path), encoding="utf-8")
    else:
        raise ValueError(f"不支持的文件格式: {suffix}，目前仅支持 .txt / .md 等文本文件")

    documents = loader.load()
    return _split_documents(documents, source=str(file_path))


def load_text(text_content, source="inline_text"):
    """
    直接从文本字符串加载并分割

    参数:
        text_content: 文本内容
        source: 来源标识

    返回:
        chunks: LangChain Document 对象列表
    """
    from langchain.schema import Document
    doc = Document(page_content=text_content, metadata={"source": source})
    return _split_documents([doc], source=source)


def _split_documents(documents, source="unknown"):
    """
    将文档分割成块

    使用 RecursiveCharacterTextSplitter，按段落 → 句子 → 标点 → 字符
    的优先级切分，确保语义完整。
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", "。", "！", "？", "；", " ", ""],
        length_function=len,
    )

    chunks = splitter.split_documents(documents)

    # 给每个块加上元数据
    for i, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = i
        chunk.metadata["source"] = source

    return chunks


def get_chunk_stats(chunks):
    """返回分块的统计信息"""
    total_chars = sum(len(c.page_content) for c in chunks)
    return {
        "total_chunks": len(chunks),
        "total_chars": total_chars,
        "avg_chunk_size": round(total_chars / len(chunks), 1) if chunks else 0,
    }
