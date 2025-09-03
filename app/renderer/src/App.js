// React/Vue/或其他前端框架的入口文件
import React from 'react';
import ReactDOM from 'react-dom';

const App = () => {
  return (
    <div>
      <h1>ZeroGrain - 极简高效智能视频内容生产平台</h1>
      <p>欢迎使用 ZeroGrain！</p>
      <button onClick={() => window.electronAPI.sendMessage('Hello from renderer!')}>
        发送消息到主进程
      </button>
    </div>
  );
};

ReactDOM.render(<App />, document.getElementById('root'));