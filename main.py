"""
功能点分析智能体主程序
启动FastAPI服务
"""

import uvicorn
from src.api.endpoints import app

if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=True
    )
