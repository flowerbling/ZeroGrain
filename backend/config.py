# 后端配置文件
import os
from dotenv import load_dotenv

load_dotenv() # 加载 .env 文件中的环境变量

class Config:
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/db/zerograin.db")
    # 其他配置项，如API密钥、模型路径等
    TTS_MODEL_PATH = os.getenv("TTS_MODEL_PATH", "./models/tts")
    FFMPEG_PATH = os.getenv("FFMPEG_PATH", "/usr/local/bin/ffmpeg") # 假设ffmpeg已安装在系统路径
    TTS_PROXY = os.getenv("TTS_PROXY", None) # 添加 TTS 代理配置
    # ...