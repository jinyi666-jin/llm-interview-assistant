import os
from langchain_chroma import Chroma
from config import CHROMA_PATH
from utils.helpers import create_deepseek_embeddings

_vectordb = None


def get_vectordb():
    global _vectordb
    if _vectordb is None:
        os.makedirs(CHROMA_PATH, exist_ok=True)
        _vectordb = Chroma(
            collection_name="llm_wiki_knowledge",
            persist_directory=CHROMA_PATH,
        )
    return _vectordb


def add_documents_to_index(documents: list, metadatas: list = None):
    vectordb = get_vectordb()
    if metadatas is None:
        metadatas = [{}] * len(documents)
    ids = [f"doc_{i}" for i in range(len(documents))]
    vectordb.add_texts(texts=documents, metadatas=metadatas, ids=ids)


def search_knowledge(query: str, top_k: int = 5) -> list:
    vectordb = get_vectordb()
    try:
        results = vectordb.similarity_search_with_score(query, k=top_k)
        return [
            {"content": doc.page_content, "metadata": doc.metadata, "score": round(score, 4)}
            for doc, score in results
        ]
    except Exception:
        return []


def clear_vector_store():
    global _vectordb
    if _vectordb is not None:
        try:
            _vectordb.delete_collection()
        except Exception:
            pass
        _vectordb = None
    import shutil
    if os.path.exists(CHROMA_PATH):
        shutil.rmtree(CHROMA_PATH, ignore_errors=True)