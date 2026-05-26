import os
import json
import hashlib
from config import RAW_DIR, WIKI_DIR, SCHEMA_DIR, CHUNK_SIZE, CHUNK_OVERLAP
from llm_wiki.parser import parse_file, clean_text, split_text
from utils.helpers import create_deepseek_llm


SYSTEM_PROMPT_COMPILE = """你是一个专业的知识编译助手。请将用户提供的文本段落编译为结构化的知识页面。

要求：
1. 提取核心概念、关键术语和定义
2. 归纳主要观点和结论
3. 标注内容之间的逻辑关系
4. 使用Markdown格式组织输出

输出格式：
## 标题
[为这段内容提取一个简明的标题]

## 核心概念
[列出关键概念和定义]

## 主要内容
[归纳整理的主要内容]

## 关键要点
- 要点1
- 要点2
- ...

## 关联标签
[提取可用于关联检索的关键词标签，用逗号分隔]
"""


def get_file_hash(filepath: str) -> str:
    hasher = hashlib.md5()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def load_file_hash_index():
    index_path = os.path.join(SCHEMA_DIR, "file_hash_index.json")
    if os.path.exists(index_path):
        with open(index_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_file_hash_index(index: dict):
    index_path = os.path.join(SCHEMA_DIR, "file_hash_index.json")
    with open(index_path, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)


def save_wiki_page(filename_base: str, chunk_index: int, content: str):
    page_filename = f"{filename_base}_chunk_{chunk_index:04d}.md"
    page_path = os.path.join(WIKI_DIR, page_filename)
    with open(page_path, "w", encoding="utf-8") as f:
        f.write(content)
    return page_filename


def load_cross_references():
    ref_path = os.path.join(SCHEMA_DIR, "cross_references.json")
    if os.path.exists(ref_path):
        with open(ref_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_cross_references(refs: dict):
    ref_path = os.path.join(SCHEMA_DIR, "cross_references.json")
    with open(ref_path, "w", encoding="utf-8") as f:
        json.dump(refs, f, ensure_ascii=False, indent=2)


def compile_file(filepath: str, progress_callback=None) -> list:
    raw_text = parse_file(filepath)
    cleaned = clean_text(raw_text)
    chunks = split_text(cleaned, CHUNK_SIZE, CHUNK_OVERLAP)

    llm = create_deepseek_llm()
    filename_base = os.path.splitext(os.path.basename(filepath))[0]
    page_files = []

    for i, chunk in enumerate(chunks):
        if progress_callback:
            progress_callback(i + 1, len(chunks))

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT_COMPILE},
            {"role": "user", "content": f"请编译以下文本内容：\n\n{chunk}"},
        ]
        try:
            result = llm.invoke(messages)
            compiled = result.content
        except Exception:
            compiled = f"## 区块{i+1}\n\n编译失败，保留原文：\n\n{chunk}"

        page_file = save_wiki_page(filename_base, i, compiled)
        page_files.append(page_file)

    return page_files


def check_knowledge_consistency() -> list:
    issues = []
    wiki_files = [f for f in os.listdir(WIKI_DIR) if f.endswith(".md")]
    if not wiki_files:
        return issues

    wiki_texts = []
    for wf in wiki_files:
        with open(os.path.join(WIKI_DIR, wf), "r", encoding="utf-8") as f:
            wiki_texts.append(f.read())

    llm = create_deepseek_llm()
    combined = "\n\n---\n\n".join(wiki_texts[:10])
    if len(combined) > 6000:
        combined = combined[:6000]

    prompt = f"""请检查以下知识页面内容是否存在信息冲突、内容缺失或逻辑不一致的问题：

{combined}

如果发现问题，请列出具体问题。如果没有发现问题，请回复"未发现一致性问题"。
"""
    try:
        result = llm.invoke(prompt)
        issues.append(result.content)
    except Exception:
        issues.append("自检执行失败，请稍后重试")

    return issues
