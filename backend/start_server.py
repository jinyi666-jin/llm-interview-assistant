#!/usr/bin/env python3
"""生产环境启动脚本"""

import os
import subprocess
import sys

def main():
    # 设置环境变量
    os.environ.setdefault("LOG_LEVEL", "INFO")
    os.environ.setdefault("UVICORN_WORKERS", "4")
    
    # 使用Gunicorn启动（生产环境推荐）
    try:
        import gunicorn
        workers = os.environ.get("UVICORN_WORKERS", "4")
        timeout = os.environ.get("UVICORN_TIMEOUT", "120")
        
        cmd = [
            "gunicorn",
            "-w", workers,
            "-k", "uvicorn.workers.UvicornWorker",
            "--timeout", timeout,
            "--bind", "0.0.0.0:8000",
            "--log-level", os.environ.get("LOG_LEVEL", "info"),
            "main:app"
        ]
        
        print(f"启动命令: {' '.join(cmd)}")
        subprocess.run(cmd, check=True)
    except ImportError:
        # 回退到uvicorn
        print("Gunicorn not installed, using uvicorn directly")
        subprocess.run([
            sys.executable, "-m", "uvicorn",
            "main:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--workers", "4"
        ], check=True)

if __name__ == "__main__":
    main()