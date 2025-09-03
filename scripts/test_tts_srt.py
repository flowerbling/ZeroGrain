import os
import sys
import uuid
from dotenv import load_dotenv

# 在测试脚本启动时加载 .env 文件
load_dotenv()

# 将项目根目录添加到 Python 路径，以便导入 backend 模块
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.src.services.tts_service import tts_service
from backend.config import Config # 导入配置

def run_tts_srt_test():
    """
    运行 TTS 和 SRT 生成功能的独立测试。
    """
    print("--- 启动 TTS 和 SRT 生成功能测试 ---")

    test_text = "这是一个测试文本，用于生成音频和字幕文件。ZeroGrain 致力于以最低成本生产有价值的视频内容。让我们一起见证 AI 技术的力量！"
    test_voice_name = "zh-CN-XiaoxiaoNeural"
    test_speech_rate = "-9%"

    # 定义输出文件路径
    test_task_id = str(uuid.uuid4())
    output_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'data', 'output'))
    output_dir = os.path.join(output_base_dir, test_task_id)
    os.makedirs(output_dir, exist_ok=True)

    audio_output_path = os.path.join(output_dir, f"{test_task_id}.mp3")
    srt_output_path = os.path.join(output_dir, f"{test_task_id}.srt")

    print(f"测试文本: {test_text}")
    print(f"语音名称: {test_voice_name}")
    print(f"语速: {test_speech_rate}")
    print(f"音频输出路径: {audio_output_path}")
    print(f"字幕输出路径: {srt_output_path}")

    try:
        tts_service.generate_audio_and_srt(
            text_content=test_text,
            audio_output_path=audio_output_path,
            srt_output_path=srt_output_path,
            voice_name=test_voice_name,
            speech_rate=test_speech_rate,
            proxy=Config.TTS_PROXY # 从配置中获取代理
        )
        print("\n--- TTS 和 SRT 生成成功！---")
        print(f"生成的音频文件: {audio_output_path}")
        print(f"生成的字幕文件: {srt_output_path}")

        # 简单验证文件是否存在
        if os.path.exists(audio_output_path) and os.path.exists(srt_output_path):
            print("文件存在验证成功。")
        else:
            print("文件存在验证失败！")

    except Exception as e:
        print(f"\n--- TTS 和 SRT 生成失败！---")
        print(f"错误信息: {e}")

    print("\n--- TTS 和 SRT 生成功能测试结束 ---")

if __name__ == "__main__":
    run_tts_srt_test()