from langchain_deepseek import ChatDeepSeek
from config import (
    DEEPSEEK_API_KEY,
    DEEPSEEK_REQUEST_URL,
    DEFAULT_MODEL,
    TEMPERATURE,
    TOP_P,
    MAX_CONTEXT_TOKENS,
    MAX_RETRY,
    RETRY_DELAY,
)
import asyncio


def create_deepseek_llm() -> ChatDeepSeek:
    return ChatDeepSeek(
        model=DEFAULT_MODEL,
        api_key=DEEPSEEK_API_KEY,
        api_base=DEEPSEEK_REQUEST_URL,
        temperature=TEMPERATURE,
        top_p=TOP_P,
        max_tokens=MAX_CONTEXT_TOKENS,
    )


def create_deepseek_embeddings():
    return None


async def llm_invoke_with_retry(messages: list, max_retry: int = MAX_RETRY) -> str:
    llm = create_deepseek_llm()
    last_error = None
    for attempt in range(max_retry):
        try:
            result = await llm.ainvoke(messages)
            return result.content
        except Exception as e:
            last_error = e
            if attempt < max_retry - 1:
                await asyncio.sleep(RETRY_DELAY * (attempt + 1))
    raise last_error


def llm_invoke_sync(messages: list) -> str:
    llm = create_deepseek_llm()
    return llm.invoke(messages).content


async def llm_stream(messages: list):
    llm = create_deepseek_llm()
    last_error = None
    for attempt in range(MAX_RETRY):
        try:
            async for chunk in llm.astream(messages):
                if chunk.content:
                    yield chunk.content
            return
        except Exception as e:
            last_error = e
            if attempt < MAX_RETRY - 1:
                await asyncio.sleep(RETRY_DELAY * (attempt + 1))
    if last_error:
        yield f"[错误] {str(last_error)}"


def make_json_response(code: int = 200, msg: str = "success", data=None):
    return {"code": code, "msg": msg, "data": data}