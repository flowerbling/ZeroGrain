# ZeroGrain - 极简高效智能视频内容生产平台

## 项目宗旨

ZeroGrain 致力于赋能个人创作者和中小企业，通过**高度自动化和极简交互**的流程，以**最低的人力成本和制作成本**，生产出具有市场价值的视频内容。我们相信，高质量的视频创作不应受限于高昂的制作费用和复杂的技术门槛，ZeroGrain 将通过智能化的工具整合，让每个人都能轻松、高效地成为视频内容的生产者。

## 核心功能

1.  **智能语音合成 (EdgeTTS)**：
    利用先进的 EdgeTTS 技术，ZeroGrain 提供高质量的在线语音合成服务。用户可以轻松将文本转化为自然流畅的旁白或对话，为视频内容注入生动的听觉体验，**无需专业配音演员或繁琐的录音过程**。

2.  **自动化多模态视频内容生成**：
    平台整合了丰富的图片库、素材库以及前沿的数字人技术，用户可以根据需求快速选择和组合视觉元素。通过**智能化的数字人驱动和自动化内容编排**，实现虚拟角色的生动演绎，极大地降低了真人出镜的成本和制作周期，**减少了人工干预的需求**。

3.  **个性化声音复刻 (SEEDVC - 可选)**：
    ZeroGrain 提供可选的 SEEDVC 功能，允许用户复刻自己的真实声音。这意味着创作者可以拥有独一无二的品牌声音，即使在不方便亲自录音时，也能通过**自动化技术**保持内容的高度个性化和一致性。

4.  **高效智能视频合成与编辑 (FFmpeg 驱动)**：
    基于强大的 FFmpeg 技术，ZeroGrain 能够将生成的音频、图片、素材、数字人表演、字幕、片头片尾等所有元素**无缝、自动化地合成**，快速生成完整的视频文件。平台提供直观的编辑流程，同时**最大限度地减少了复杂��手动操作**，让用户轻松实现专业级的后期制作效果。

## 价值主张

ZeroGrain 打破了传统视频制作的壁垒，通过集成前沿的 AI 技术和开源工具，并以**“极简交互，自动化生产”**为核心理念，将视频内容生产的**总成本（包括人力和时间成本）降至最低**。无论是用于社交媒体营销、知识分享、产品推广还是个人表达，ZeroGrain 都能帮助用户以最经济、最便捷、**最少人工干预**的方式，将创意转化为引人入胜的视频作品，实现内容价值的最大化。

## 技术方案

### 整体架构
ZeroGrain 采用客户端-服务器架构，前端使用 Electron 构建跨平台桌面应用，后端使用 Python FastAPI 提供服务和处理核心逻辑。

### 主要技术栈

*   **前端 (Electron)**:
    *   **框架**: Electron (提供跨平台桌面应用能力)
    *   **UI**: 基于 Web 技术 (HTML, CSS, JavaScript/TypeScript)，可集成 React/Vue 等前端框架。
    *   **通信**: Electron 的 `ipcRenderer` 和 `ipcMain` 进行前后端通信。

*   **后端 (Python)**:
    *   **Web 框架**: FastAPI (构建高性能异步 API 服务)
    *   **语音合成**: `edge_tts` 库 (利用 EdgeTTS 服务进行文本转语音)
    *   **文本处理**: `langchain_text_splitters.RecursiveCharacterTextSplitter` (智能文本分块，优化 TTS 处理)
    *   **字幕处理**: `srt` 库 (生成和处理 SRT 字幕文件)
    *   **音频处理**: `librosa` 库 (用于音频时长计算，辅助字幕时间戳同步)
    *   **任务调度**: Python `concurrent.futures.ThreadPoolExecutor` (管理后台长时间运行的视频生成任务)
    *   **数据库**: SQLite (通过 `SQLAlchemy` ORM 进行数据存储，用于管理视频任务状态和元数据)
    *   **配置管理**: `.env` 文件和 `python-dotenv` (灵活管理环境变量和敏感配置)
    *   **代理支持**: `edge_tts` 集成代理配置，支持通过环境变量设置代理。

*   **视频合成**:
    *   **核心工具**: FFmpeg (强大的音视频处理工具，用于合成视频、添加字幕、数字人动画等)

### 目录结构

```
.
├── app/                      # Electron 前端应用
│   ├── main.js               # Electron 主进程
│   ├── preload.js            # 预加载脚本，用于安全地暴露 Node.js API
│   └── renderer/             # 前端 UI 代码 (HTML, CSS, JavaScript/TypeScript)
│       ├── index.html        # 前端入口 HTML
│       └── src/
│           └── App.js        # 前端应用主组件 (React/Vue/等)
├── backend/                  # Python 后端服务
│   ├── __init__.py           # 使 backend 目录成为 Python 包
│   ├── config.py             # 后端配置文件 (加载 .env)
│   ├── main.py               # 后端服务启动文件 (FastAPI, lifespan 事件处理)
│   └── src/
│       ├── __init__.py       # Python 包初始化
│       ├── api/
│       │   └── routes.py     # 后端 API 路由定义
│       ├── database/
│       │   └── db_manager.py # 数据库管理 (SQLite, SQLAlchemy)
│       ├── services/
│       │   ├── digital_human_service.py # 数字人服务 (待实现)
│       │   ├── tts_service.py           # TTS 语音合成服务 (已实现文本转语音和字幕生成)
│       │   └── video_synthesis_service.py # 视频合成服务 (待实现)
│       └── tasks/
│           └── task_manager.py # 后台任务管理 (线程池)
├── data/                     # 本地数据存储
│   ├── assets/               # 用户上传或内置的图片/素材
│   ├── db/                   # 数据库文件
│   └── output/               # 生成的视频文件
├── scripts/                  # 辅助脚本
│   ├── build.sh              # 构建脚本
│   ├── start_dev.sh          # 开发环境启动脚本
│   └── test_tts_srt.py       # TTS 和 SRT 生成功能测试脚本
├── tests/                    # 测试文件
│   ├── test_backend.py       # 后端测试
│   └── test_frontend.js      # 前端测试
├── .env                      # 环境变量配置文件
├── .gitignore
├── .python-version
├── pyproject.toml
└── README.md