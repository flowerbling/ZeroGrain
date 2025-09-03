// Electron 预加载脚本
// 在这里安全地暴露 Node.js API 给渲染进程
const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  // 示例：向主进程发送消息
  sendMessage: (message) => ipcRenderer.send('message-from-renderer', message),
  // 示例：从主进程接收消息
  onMessage: (callback) => ipcRenderer.on('message-from-main', (event, ...args) => callback(...args)),
  // 示例：调用后端服务
  invokeBackend: (method, ...args) => ipcRenderer.invoke('invoke-backend', method, ...args),
});