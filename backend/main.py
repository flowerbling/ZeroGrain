# 后端主文件，负责启动服务和任务调度
import uvicorn
from fastapi import FastAPI
from dotenv import load_dotenv
import os
from contextlib import asynccontextmanager

# 在应用启动前加载 .env 文件
load_dotenv()

# 从环境变量获取端口，如果未设置则使用默认值
APP_PORT = int(os.getenv("APP_PORT", 8000))

from .src.api.routes import router
from .src.tasks.task_manager import TaskManager
from .src.database.db_manager import init_db

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 应用启动时执行
    init_db()
    TaskManager.start_scheduler()
    print("Backend service started.")
    yield
    # 应用关闭时执行
    TaskManager.stop_scheduler()
    print("Backend service stopped.")

app = FastAPI(title="ZeroGrain Backend API", lifespan=lifespan)
app.include_router(router)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=APP_PORT)