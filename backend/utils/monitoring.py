import time
import psutil
from collections import defaultdict
from utils.logger import setup_logger

logger = setup_logger("monitoring")

# 性能指标存储
_metrics = {
    "request_count": 0,
    "total_response_time": 0,
    "error_count": 0,
    "start_time": time.time(),
    "response_times": defaultdict(list)
}

def record_request(endpoint: str, response_time: float, success: bool = True):
    """记录请求指标"""
    _metrics["request_count"] += 1
    _metrics["total_response_time"] += response_time
    _metrics["response_times"][endpoint].append(response_time)
    
    if not success:
        _metrics["error_count"] += 1

def get_metrics():
    """获取性能指标"""
    uptime = time.time() - _metrics["start_time"]
    
    avg_response_time = (
        _metrics["total_response_time"] / _metrics["request_count"]
        if _metrics["request_count"] > 0 else 0
    )
    
    # 获取系统资源使用情况
    cpu_percent = psutil.cpu_percent()
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    return {
        "uptime": format_uptime(uptime),
        "request_count": _metrics["request_count"],
        "error_count": _metrics["error_count"],
        "avg_response_time_ms": round(avg_response_time * 1000, 2),
        "cpu_percent": cpu_percent,
        "memory_usage_percent": memory.percent,
        "memory_available_mb": round(memory.available / (1024 * 1024), 2),
        "disk_usage_percent": disk.percent,
        "endpoint_stats": {
            endpoint: {
                "count": len(times),
                "avg_ms": round(sum(times) / len(times) * 1000, 2) if times else 0,
                "max_ms": round(max(times) * 1000, 2) if times else 0,
                "min_ms": round(min(times) * 1000, 2) if times else 0
            }
            for endpoint, times in _metrics["response_times"].items()
        }
    }

def format_uptime(seconds: float) -> str:
    """格式化运行时间"""
    days = int(seconds // (24 * 3600))
    hours = int((seconds % (24 * 3600)) // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    
    if days > 0:
        return f"{days}天 {hours}小时 {minutes}分钟"
    elif hours > 0:
        return f"{hours}小时 {minutes}分钟"
    elif minutes > 0:
        return f"{minutes}分钟 {secs}秒"
    else:
        return f"{secs}秒"

def log_periodic_metrics():
    """定期记录性能指标"""
    metrics = get_metrics()
    logger.info(f"系统状态 - CPU: {metrics['cpu_percent']}%, 内存: {metrics['memory_usage_percent']}%, "
                f"请求数: {metrics['request_count']}, 平均响应: {metrics['avg_response_time_ms']}ms")