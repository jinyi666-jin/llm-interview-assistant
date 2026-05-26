import uvicorn
import asyncio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import CORS_ORIGINS, LOG_LEVEL
from database.models import init_db
from api.routes import router
from middleware.security import security_middleware
from middleware.performance import performance_middleware
from utils.logger import setup_logger
from utils.monitoring import get_metrics, log_periodic_metrics

app = FastAPI(
    title="智能面试助手",
    description="AI面试辅助系统 - 后端服务",
    version="1.0.0",
)

# 配置日志
logger = setup_logger("main")

# 安全中间件（先执行）
app.middleware("http")(security_middleware)

# 性能监控中间件（后执行）
app.middleware("http")(performance_middleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/api/health")
def health_check():
    """健康检查接口"""
    return {"code": 200, "msg": "服务正常", "data": {"status": "healthy"}}


@app.get("/api/metrics")
def get_performance_metrics():
    """获取性能指标"""
    return {"code": 200, "msg": "success", "data": get_metrics()}


async def periodic_logging():
    """定期记录日志"""
    while True:
        log_periodic_metrics()
        await asyncio.sleep(60)  # 每分钟记录一次


@app.on_event("startup")
async def startup():
    init_db()
    logger.info("服务启动成功")
    # 启动定期日志任务
    asyncio.create_task(periodic_logging())


@app.on_event("shutdown")
def shutdown():
    logger.info("服务关闭")


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level=LOG_LEVEL.lower(),
    )