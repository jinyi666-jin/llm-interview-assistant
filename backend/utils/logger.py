import logging
import os
from logging.handlers import RotatingFileHandler
from config import LOG_DIR, LOG_LEVEL, LOG_MAX_SIZE, LOG_BACKUP_COUNT

def setup_logger(name: str = "app") -> logging.Logger:
    """配置日志记录器"""
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, LOG_LEVEL.upper()))
    
    # 避免重复添加处理器
    if logger.handlers:
        return logger
    
    # 格式化器
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s"
    )
    
    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    
    # 文件处理器（带轮转）
    file_handler = RotatingFileHandler(
        os.path.join(LOG_DIR, "app.log"),
        maxBytes=LOG_MAX_SIZE,
        backupCount=LOG_BACKUP_COUNT,
        encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    
    # 错误日志处理器
    error_handler = RotatingFileHandler(
        os.path.join(LOG_DIR, "error.log"),
        maxBytes=LOG_MAX_SIZE,
        backupCount=LOG_BACKUP_COUNT,
        encoding="utf-8"
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)
    
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    logger.addHandler(error_handler)
    
    return logger

def log_request(request, response=None, error=None):
    """记录请求日志"""
    logger = setup_logger("request")
    try:
        client_ip = request.client.host
        method = request.method
        url = str(request.url)
        status_code = response.status_code if response else 500
        
        log_info = {
            "client_ip": client_ip,
            "method": method,
            "url": url,
            "status_code": status_code
        }
        
        if error:
            logger.error(f"请求失败: {log_info}, 错误: {str(error)}")
        else:
            logger.info(f"请求完成: {log_info}")
    except Exception as e:
        logger.error(f"记录请求日志失败: {str(e)}")