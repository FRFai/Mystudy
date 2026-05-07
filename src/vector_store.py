"""
向量数据库模块

负责：将文档文本块向量化并存储到 ChromaDB，支持语义检索
使用 LangChain 的 Chroma 封装 + HuggingFace Embeddings

注意：使用线程安全的懒加载单例模式初始化 Embedding 模型，
避免 Streamlit 多线程环境下重复初始化导致网络请求冲突。
"""
import os
import threading

os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
os.environ.setdefault("HF_OFFLINE", "1")

from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from src.config import CHROMA_DIR, EMBEDDING_MODEL

# 全局单例 + 线程锁
_embeddings = None
_embeddings_lock = threading.Lock()


def _get_embeddings():
    """线程安全的懒加载单例，确保 Embedding 模型只初始化一次"""
    global _embeddings
    if _embeddings is None:
        with _embeddings_lock:
            if _embeddings is None:
                _embeddings = HuggingFaceEmbeddings(
                    model_name=EMBEDDING_MODEL,
                    model_kwargs={"device": "cpu"},
                    encode_kwargs={"normalize_embeddings": True},
                )
    return _embeddings


class VectorStoreManager:
    """ChromaDB 向量库管理器（使用 LangChain 封装）"""

    def __init__(self):
        self.embeddings = _get_embeddings()
        self.store = Chroma(
            persist_directory=str(CHROMA_DIR),
            embedding_function=self.embeddings,
            collection_name="smartta_docs",
        )

    def add_documents(self, chunks):
        ids = self.store.add_documents(chunks)
        self.store.persist()
        return ids

    def similarity_search(self, query, k=3):
        collection_size = self.store._collection.count()
        actual_k = min(k, collection_size) if collection_size > 0 else 1

        if actual_k == 0:
            return {
                "documents": [[]],
                "metadatas": [[]],
                "distances": [[]],
            }

        docs = self.store.similarity_search_with_score(query, k=actual_k)
        documents = [[d[0].page_content for d in docs]]
        metadatas = [[d[0].metadata for d in docs]]
        distances = [[float(d[1]) for d in docs]]

        return {
            "documents": documents,
            "metadatas": metadatas,
            "distances": distances,
        }

    def get_all_documents(self):
        results = self.store.get(include=["metadatas"])
        return results

    def count(self):
        try:
            return self.store._collection.count()
        except Exception:
            return 0

    def get_sources(self):
        try:
            results = self.store.get(include=["metadatas"])
        except Exception:
            return []

        if not results or "metadatas" not in results or not results["metadatas"]:
            return []

        sources = set()
        for meta in results["metadatas"]:
            if "source" in meta:
                sources.add(meta["source"])
        return sorted(sources)

    def delete_all(self):
        try:
            self.store.delete_collection()
        except Exception:
            pass
        self.store = Chroma(
            persist_directory=str(CHROMA_DIR),
            embedding_function=self.embeddings,
            collection_name="smartta_docs",
        )
        self.store.persist()

    def delete_by_source(self, source):
        try:
            results = self.store.get(where={"source": source})
            if results and "ids" in results and results["ids"]:
                self.store.delete(results["ids"])
                self.store.persist()
                return len(results["ids"])
        except Exception:
            pass
        return 0
