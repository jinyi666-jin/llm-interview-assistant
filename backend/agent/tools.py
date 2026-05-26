TOOL_KNOWLEDGE_SUMMARY = "knowledge_summary"
TOOL_TEXT_ANALYSIS = "text_analysis"
TOOL_CONTENT_EXPAND = "content_expand"

TOOL_DESCRIPTIONS = {
    TOOL_KNOWLEDGE_SUMMARY: "知识汇总工具：梳理零散内容，提炼核心信息要点",
    TOOL_TEXT_ANALYSIS: "文本分析工具：解析内容逻辑架构，标注关键内容",
    TOOL_CONTENT_EXPAND: "内容拓展工具：基于现有知识库延伸相关解读内容",
}


def execute_knowledge_summary(knowledge_texts: list) -> str:
    combined = "\n\n".join(knowledge_texts)
    prompt = f"""请对以下知识内容进行汇总提炼，输出结构化摘要：

{combined}

请按以下格式输出：
## 知识汇总
### 核心主题
[归纳的核心主题]

### 关键信息点
- 要点1
- 要点2
- ...

### 内容关联
[分析各知识点之间的关联关系]

### 总结
[整体总结]
"""
    from utils.helpers import llm_invoke_sync
    return llm_invoke_sync([{"role": "user", "content": prompt}])


def execute_text_analysis(knowledge_texts: list) -> str:
    combined = "\n\n".join(knowledge_texts)
    prompt = f"""请对以下文本进行深度分析，解析其逻辑架构并标注关键内容：

{combined}

请按以下格式输出：
## 文本分析
### 逻辑架构
[分析文本的逻辑结构和组织方式]

### 关键内容标注
[提取并标注文中的关键信息]

### 论证链条
[梳理文中的论证过程和逻辑关系]

### 隐含假设
[分析文中可能存在的隐含前提和假设]
"""
    from utils.helpers import llm_invoke_sync
    return llm_invoke_sync([{"role": "user", "content": prompt}])


def execute_content_expand(knowledge_texts: list) -> str:
    combined = "\n\n".join(knowledge_texts)
    prompt = f"""请基于以下知识库内容，延伸拓展相关的解读和分析：

{combined}

请按以下格式输出：
## 内容拓展
### 深度解读
[对核心内容的深度解读]

### 延伸知识
[与主题相关但文档中未充分展开的知识]

### 应用场景
[知识可能的应用场景和实践建议]

### 学习路径
[进一步学习的建议方向]
"""
    from utils.helpers import llm_invoke_sync
    return llm_invoke_sync([{"role": "user", "content": prompt}])
