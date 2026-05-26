from fastapi import Request, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from utils.rate_limit import is_rate_limited, get_remaining_requests
from config import API_KEY

security = HTTPBearer(auto_error=False)

async def security_middleware(request: Request, call_next):
    # 获取客户端IP
    client_ip = request.client.host
    
    # 检查速率限制
    if is_rate_limited(client_ip):
        raise HTTPException(
            status_code=429,
            detail=f"请求过于频繁，请稍后重试。剩余请求数: {get_remaining_requests(client_ip)}"
        )
    
    # 检查API密钥（如果配置了）
    if API_KEY:
        credentials: HTTPAuthorizationCredentials = await security(request)
        if not credentials or credentials.credentials != API_KEY:
            raise HTTPException(status_code=401, detail="未授权访问")
    
    response = await call_next(request)
    
    # 添加安全响应头
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    
    return response