#!/bin/bash

echo "Starting ZeroGrain development environment..."

# 启动后端服务
echo "Starting backend service..."
# 假设您已经安装了uvicorn和fastapi
# 您可能需要先激活您的Python虚拟环境
# source .venv/bin/activate
cd backend && uvicorn main:app --reload --port 8000 &
BACKEND_PID=$!
cd ..

echo "Backend service started with PID: $BACKEND_PID"

# 启动前端 Electron 应用
echo "Starting Electron app..."
# 假设您已经安装了electron和npm依赖
# 您可能需要先运行 npm install
cd app && npm start &
FRONTEND_PID=$!
cd ..

echo "Electron app started with PID: $FRONTEND_PID"

echo "Development environment is running. Press Ctrl+C to stop."

# 等待所有子进程结束
wait $BACKEND_PID $FRONTEND_PID

echo "ZeroGrain development environment stopped."