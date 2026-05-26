import time
from collections import defaultdict
from config import RATE_LIMIT_MAX_REQUESTS, RATE_LIMIT_WINDOW_SECONDS

# 简单的内存速率限制器
_rate_limit_store = defaultdict(list)

def is_rate_limited(client_ip: str) -> bool:
    """
    检查客户端是否超出请求限制
    :param client_ip: 客户端IP地址
    :return: True表示被限制，False表示允许请求
    """
    max_requests = RATE_LIMIT_MAX_REQUESTS
    window_seconds = RATE_LIMIT_WINDOW_SECONDS
    
    now = time.time()
    timestamps = _rate_limit_store[client_ip]
    
    # 移除过期的时间戳
    timestamps = [t for t in timestamps if now - t < window_seconds]
    
    if len(timestamps) >= max_requests:
        _rate_limit_store[client_ip] = timestamps
        return True
    
    timestamps.append(now)
    _rate_limit_store[client_ip] = timestamps
    return False

def get_remaining_requests(client_ip: str) -> int:
    """获取剩余请求数"""
    max_requests = RATE_LIMIT_MAX_REQUESTS
    window_seconds = RATE_LIMIT_WINDOW_SECONDS
    
    now = time.time()
    timestamps = _rate_limit_store[client_ip]
    timestamps = [t for t in timestamps if now - t < window_seconds]
    return max_requests - len(timestamps)