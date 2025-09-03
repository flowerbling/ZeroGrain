# 后端 API 路由
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..services.tts_service import tts_service
from ..services.video_synthesis_service import video_synthesis_service
from ..services.digital_human_service import digital_human_service
from ..tasks.task_manager import TaskManager, example_long_running_task
from ..database.db_manager import get_db, VideoTask
import uuid
import os # 导入 os 模块用于路径操作

router = APIRouter()

@router.get("/")
async def read_root():
    return {"message": "ZeroGrain Backend API is running!"}

@router.post("/generate_video/")
async def generate_video(
    text_content: str,
    voice_name: str = "zh-CN-XiaoxiaoNeural",
    speech_rate: str = "-9%",
    proxy: str = None, # 添加代理参数
    db: Session = Depends(get_db)
):
    task_id = str(uuid.uuid4())
    
    # 定义输出文件路径
    output_dir = os.path.join("data", "output", task_id)
    os.makedirs(output_dir, exist_ok=True) # 确保输出目录存在

    audio_output_path = os.path.join(output_dir, f"{task_id}.mp3")
    srt_output_path = os.path.join(output_dir, f"{task_id}.srt")

    new_task = VideoTask(
        task_id=task_id,
        input_text=text_content,
        status="pending",
        progress=0,
        output_path=output_dir # 存储输出目录，方便后续查找
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    # 提交任务到后台线程池
    # 实际的视频生成任务将包括 TTS、数字人、视频合成等步骤
    # 这里我们先调用 TTS 服务作为第一步
    TaskManager.submit_task(
        tts_service.generate_audio_and_srt,
        text_content,
        audio_output_path,
        srt_output_path,
        voice_name,
        speech_rate,
        proxy # 传递代理参数
    )

    return {"task_id": task_id, "status": "Video generation task submitted successfully."}

@router.get("/task_status/{task_id}")
async def get_task_status(task_id: str, db: Session = Depends(get_db)):
    task = db.query(VideoTask).filter(VideoTask.task_id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"task_id": task.task_id, "status": task.status, "progress": task.progress, "output_path": task.output_path}

# 移除 tts_generate 路由，因为其功能已被 generate_video 包含
# @router.post("/tts/")
# async def tts_generate(text: str, voice_id: str = "zh-CN-XiaoxiaoNeural"):
#     audio_data = tts_service.generate_audio(text, voice_id)
#     return {"message": "Audio generated (dummy data)", "audio_length": len(audio_data)}

@router.post("/digital_human/")
async def digital_human_generate(text: str, voice_id: str, avatar_id: str):
    animation_data = digital_human_service.generate_digital_human_animation(text, voice_id, avatar_id)
    return {"message": "Digital human animation generated (dummy data)", "data": animation_data}