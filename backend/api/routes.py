import os
import json
import uuid
import datetime
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse, JSONResponse
from sqlalchemy.orm import Session
from sse_starlette.sse import EventSourceResponse

from config import UPLOAD_DIR, RAW_DIR
from database.models import get_db
from database import crud
from llm_wiki.compiler import compile_file, check_knowledge_consistency
from llm_wiki.parser import parse_file
from rag.retriever import add_documents_to_index, search_knowledge, clear_vector_store
from agent.agent_core import decide_intent, execute_tool
from agent import tools as agent_tools
from utils.helpers import create_deepseek_llm, make_json_response

router = APIRouter(prefix="/api")


QA_SYSTEM_PROMPT = """你是一个基于知识库的智能问答助手。请根据提供的参考资料回答用户问题。

规则：
1. 如果参考资料中有相关信息，请基于资料内容回答，并在回复末尾注明来源
2. 如果参考资料中完全没有相关信息，请直接回复"抱歉，知识库中暂无相关内容，无法回答该问题。"
3. 不要编造任何不在参考资料中的信息
4. 回答要条理清晰，简洁准确"""


@router.post("/upload")
async def upload_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    allowed_extensions = {".pdf", ".txt", ".docx"}
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in allowed_extensions:
        return make_json_response(400, f"不支持的文件格式: {ext}，仅支持 PDF、TXT、DOCX")

    file_id = uuid.uuid4().hex[:12]
    saved_name = f"{file_id}{ext}"
    saved_path = os.path.join(UPLOAD_DIR, saved_name)

    content = await file.read()
    if len(content) == 0:
        return make_json_response(400, "文件内容为空")

    with open(saved_path, "wb") as f:
        f.write(content)

    raw_copy_path = os.path.join(RAW_DIR, file.filename)
    with open(raw_copy_path, "wb") as f:
        f.write(content)

    record = crud.add_file_record(db, file.filename or saved_name, saved_path, "pending")

    return make_json_response(200, "文件上传成功", {
        "id": record.id,
        "filename": record.filename,
        "status": record.compile_status,
    })


@router.post("/compile")
async def compile_knowledge(request: Request, db: Session = Depends(get_db)):
    body = await request.json() or {}
    file_id = body.get("file_id")
    filepath = None
    filename = None

    if file_id:
        record = crud.get_file_by_id(db, file_id)
        if not record:
            return make_json_response(404, "文件记录不存在")
        filepath = record.filepath
        filename = record.filename
        crud.update_file_status(db, file_id, "compiling")
    else:
        existing_files = crud.get_pending_files(db)
        if not existing_files:
            return make_json_response(400, "没有待编译的文件")
        record = existing_files[0]
        filepath = record.filepath
        filename = record.filename
        file_id = record.id
        crud.update_file_status(db, file_id, "compiling")

    if not filepath or not os.path.exists(filepath):
        if file_id:
            crud.update_file_status(db, file_id, "failed")
        return make_json_response(404, "文件不存在")

    async def event_generator():
        try:
            yield {"event": "status", "data": json.dumps({"status": "parsing", "message": "正在解析文档..."})}

            try:
                raw_text = parse_file(filepath)
            except Exception as e:
                yield {"event": "error", "data": json.dumps({"message": f"文档解析失败: {str(e)}"})}
                if file_id:
                    crud.update_file_status(db, file_id, "failed")
                return

            from llm_wiki.parser import clean_text, split_text
            from config import CHUNK_SIZE, CHUNK_OVERLAP
            cleaned = clean_text(raw_text)
            chunks = split_text(cleaned, CHUNK_SIZE, CHUNK_OVERLAP)

            yield {"event": "status", "data": json.dumps({"status": "compiling", "message": f"文档共{len(chunks)}个分段，开始编译...", "total": len(chunks)})}

            page_files = []
            all_compiled_texts = []
            llm = create_deepseek_llm()
            filename_base = os.path.splitext(os.path.basename(filepath))[0]

            from llm_wiki.compiler import save_wiki_page, SYSTEM_PROMPT_COMPILE

            for i, chunk in enumerate(chunks):
                yield {"event": "status", "data": json.dumps({"status": "compiling", "current": i + 1, "total": len(chunks), "message": f"正在编译第{i+1}/{len(chunks)}段..."})}

                messages = [
                    {"role": "system", "content": SYSTEM_PROMPT_COMPILE},
                    {"role": "user", "content": f"请编译以下文本内容：\n\n{chunk}"},
                ]
                try:
                    result = llm.invoke(messages)
                    compiled = result.content
                except Exception as e:
                    compiled = f"## 区块{i+1}\n\n编译失败，保留原文：\n\n{chunk}"

                page_file = save_wiki_page(filename_base, i, compiled)
                page_files.append(page_file)
                all_compiled_texts.append(compiled)

            add_documents_to_index(all_compiled_texts)

            if file_id:
                crud.update_file_status(db, file_id, "completed")

            yield {"event": "complete", "data": json.dumps({
                "message": f"编译完成，共生成{len(page_files)}个知识页面",
                "page_files": page_files,
                "total": len(page_files),
            })}
        except Exception as e:
            yield {"event": "error", "data": json.dumps({"message": f"编译过程发生错误: {str(e)}"})}
            if file_id:
                crud.update_file_status(db, file_id, "failed")

    return EventSourceResponse(event_generator())


@router.get("/files")
def list_files(db: Session = Depends(get_db)):
    files = crud.get_all_files(db)
    return make_json_response(200, "success", [f.to_dict() for f in files])


@router.delete("/files/{file_id}")
def delete_file(file_id: int, db: Session = Depends(get_db)):
    record = crud.get_file_by_id(db, file_id)
    if not record:
        return make_json_response(404, "文件不存在")
    if os.path.exists(record.filepath):
        os.remove(record.filepath)
    crud.delete_file_record(db, file_id)
    return make_json_response(200, "文件已删除")


@router.delete("/files/clear")
def clear_all_knowledge(db: Session = Depends(get_db)):
    files = crud.get_all_files(db)
    for f in files:
        if os.path.exists(f.filepath):
            try:
                os.remove(f.filepath)
            except Exception:
                pass
    crud.clear_all_files(db)
    clear_vector_store()
    return make_json_response(200, "知识库已清空")


@router.post("/chat")
async def chat(request: Request, db: Session = Depends(get_db)):
    body = await request.json()
    user_message = body.get("message", "").strip()
    session_id = body.get("session_id", str(uuid.uuid4().hex[:16]))

    if not user_message:
        return make_json_response(400, "消息不能为空")

    crud.save_message(db, session_id, "user", user_message)

    async def event_generator():
        history = crud.get_conversation_history(db, session_id, limit=10)
        messages = []
        for h in history:
            messages.append({"role": h.role, "content": h.content})
        messages.append({"role": "user", "content": user_message})

        full_answer = ""
        from utils.helpers import llm_stream
        async for chunk in llm_stream(messages):
            full_answer += chunk
            yield {"event": "message", "data": json.dumps({"content": chunk})}

        crud.save_message(db, session_id, "assistant", full_answer)
        yield {"event": "done", "data": json.dumps({"sources": [], "mode": "chat"})}

    return EventSourceResponse(event_generator())


@router.post("/chat/new")
def new_chat():
    session_id = uuid.uuid4().hex[:16]
    return make_json_response(200, "新会话已创建", {"session_id": session_id})


@router.delete("/chat/{session_id}")
def clear_chat(session_id: str, db: Session = Depends(get_db)):
    crud.clear_conversation(db, session_id)
    return make_json_response(200, "会话已清空")


@router.get("/chat/{session_id}/history")
def get_chat_history(session_id: str, db: Session = Depends(get_db)):
    history = crud.get_conversation_history(db, session_id)
    return make_json_response(200, "success", [h.to_dict() for h in history])


@router.get("/chat/sessions")
def get_all_sessions(db: Session = Depends(get_db)):
    sessions = crud.get_all_sessions(db)
    return make_json_response(200, "success", sessions)


@router.post("/check")
def check_knowledge():
    issues = check_knowledge_consistency()
    return make_json_response(200, "success", {"issues": issues})


@router.get("/health")
def health_check():
    return make_json_response(200, "服务正常")