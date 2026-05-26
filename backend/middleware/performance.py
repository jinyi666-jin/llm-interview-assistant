import time
from fastapi import Request
from utils.monitoring import record_request
from utils.logger import log_request, setup_logger

logger = setup_logger("performance")

async def performance_middleware(request: Request, call_next):
    """性能监控中间件"""
    start_time = time.time()
    
    try:
        response = await call_next(request)
        response_time = time.time() - start_time
        
        # 记录指标
        endpoint = request.url.path
        record_request(endpoint, response_time, success=True)
        
        # 记录请求日志
        log_request(request, response)
        
        # 添加响应时间头
        response.headers["X-Response-Time"] = f"{response_time:.4f}s"
        
        # 慢请求警告
        if response_time > 5:
            logger.warning(f"慢请求: {request.method} {endpoint} 耗时 {response_time:.2f}s")
        
        return response
        
    except Exception as e:
        response_time = time.time() - start_time
        record_request(request.url.path, response_time, success=False)
        log_request(request, error=e)
        raise