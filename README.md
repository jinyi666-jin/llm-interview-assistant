# 智能面试助手

AI面试辅助系统，基于 DeepSeek LLM 构建。

## 功能特性

- ✅ 智能问答：基于 DeepSeek API 的智能对话
- ✅ 历史对话：支持会话管理和历史记录
- ✅ 知识库管理：上传文档构建知识库
- ✅ 文档编译：自动解析和编译上传的文档
- ✅ 安全配置：请求频率限制和API密钥认证
- ✅ 性能监控：实时性能指标和日志记录

## 技术栈

### 后端
- Python 3.11+
- FastAPI
- LangChain
- DeepSeek API
- SQLite
- ChromaDB

### 前端
- Vue 3
- Element Plus
- Vite

## 快速开始

### 环境要求
- Python 3.11+
- Node.js 18+

### 安装依赖

```bash
# 后端
cd backend
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 前端
cd frontend
npm install --registry=https://registry.npmmirror.com
```

### 配置环境变量

在 `backend/.env` 文件中配置：

```env
DEEPSEEK_API_KEY=你的DeepSeek API密钥
```

### 启动服务

```bash
# 启动后端
cd backend
python main.py

# 启动前端
cd frontend
npm run dev
```

### 访问应用

- 前端：http://localhost:3000
- 后端API：http://localhost:8000

## API接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/health` | GET | 健康检查 |
| `/api/metrics` | GET | 性能指标 |
| `/api/chat` | POST | 智能对话 |
| `/api/chat/sessions` | GET | 获取会话列表 |
| `/api/upload` | POST | 上传文件 |
| `/api/compile` | POST | 编译文档 |

## 部署

### Docker部署

```bash
docker-compose up -d
```

## 项目结构

```
智能面试助手/
├── backend/                 # 后端服务
│   ├── api/                 # API路由
│   ├── database/            # 数据库模型
│   ├── llm_wiki/           # 知识库编译
│   ├── rag/                 # 检索增强
│   ├── middleware/          # 中间件
│   ├── utils/               # 工具函数
│   └── main.py              # 入口文件
├── frontend/                # 前端应用
│   ├── src/                 # 源代码
│   │   ├── components/      # 组件
│   │   ├── api/             # API调用
│   │   └── store/           # 状态管理
│   └── package.json         # 依赖配置
└── docker-compose.yml       # Docker配置
```

## 许可证

MIT License