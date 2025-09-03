#!/bin/bash

echo "Building ZeroGrain application..."

# 构建后端
echo "Building backend..."
# 这里可以添加后端打包的命令，例如：
# pip install -r backend/requirements.txt
# pyinstaller --onefile backend/main.py

echo "Backend build complete."

# 构建前端 Electron 应用
echo "Building Electron app..."
# 假设您已经安装了electron-builder
cd app && npm install && npm run build
cd ..

echo "Electron app build complete."

echo "ZeroGrain build process finished."