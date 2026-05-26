from agent.tools import (
    TOOL_KNOWLEDGE_SUMMARY,
    TOOL_TEXT_ANALYSIS,
    TOOL_CONTENT_EXPAND,
    TOOL_DESCRIPTIONS,
    execute_knowledge_summary,
    execute_text_analysis,
    execute_content_expand,
)
from utils.helpers import llm_invoke_sync


AGENT_DECISION_PROMPT = """你是一个智能任务处理助手。根据用户的请求，判断应该使用哪种处理模式。

处理模式说明：
1. "qa" - 知识库问答：用户询问知识库内容，需要检索知识库来回答
2. "knowledge_summary" - 知识汇总：用户要求梳理总结知识内容
3. "text_analysis" - 文本分析：用户要求分析文本结构、逻辑
4. "content_expand" - 内容拓展：用户要求基于知识进行延伸拓展
5. "chat" - 普通对话：用户进行一般性对话、闲聊

请分析用户请求，只输出对应的模式标识（如 "qa"），不要输出其他内容。

用户请求：{user_message}

处理模式："""


def decide_intent(user_message: str) -> str:
    user_message = user_message.strip().lower()
    
    chat_keywords = ["你好", "您好", "hello", "hi", "嗨", "在吗", "在", "你是谁", "介绍一下", "你叫什么", "能帮我", "谢谢", "感谢", "再见", "拜拜"]
    summary_keywords = ["总结", "汇总", "概括", "整理", "归纳", "提炼", "梳理"]
    analysis_keywords = ["分析", "解析", "结构", "逻辑", "论证", "关系"]
    expand_keywords = ["拓展", "延伸", "深入", "详细", "更多", "相关"]
    
    if any(keyword in user_message for keyword in chat_keywords):
        return "chat"
    
    if any(keyword in user_message for keyword in summary_keywords):
        return TOOL_KNOWLEDGE_SUMMARY
    
    if any(keyword in user_message for keyword in analysis_keywords):
        return TOOL_TEXT_ANALYSIS
    
    if any(keyword in user_message for keyword in expand_keywords):
        return TOOL_CONTENT_EXPAND
    
    return "qa"


def execute_tool(tool_name: str, knowledge_texts: list) -> str:
    tool_map = {
        TOOL_KNOWLEDGE_SUMMARY: execute_knowledge_summary,
        TOOL_TEXT_ANALYSIS: execute_text_analysis,
        TOOL_CONTENT_EXPAND: execute_content_expand,
    }
    if tool_name in tool_map:
        return tool_map[tool_name](knowledge_texts)
    return f"未知处理模式: {tool_name}"