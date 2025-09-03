# 后台任务管理模块
from concurrent.futures import ThreadPoolExecutor
import time

class TaskManager:
    _executor = None
    _scheduler_running = False

    @classmethod
    def start_scheduler(cls):
        if not cls._scheduler_running:
            cls._executor = ThreadPoolExecutor(max_workers=5)
            cls._scheduler_running = True
            print("Task scheduler started.")

    @classmethod
    def stop_scheduler(cls):
        if cls._scheduler_running:
            cls._executor.shutdown(wait=True)
            cls._scheduler_running = False
            print("Task scheduler stopped.")

    @classmethod
    def submit_task(cls, func, *args, **kwargs):
        if not cls._scheduler_running:
            raise RuntimeError("Task scheduler is not running.")
        future = cls._executor.submit(func, *args, **kwargs)
        return future

    @classmethod
    def get_task_status(cls, task_id):
        # ���际实现需要存储任务状态
        return {"task_id": task_id, "status": "pending", "progress": 0}

# 示例任务
def example_long_running_task(task_id):
    print(f"Task {task_id} started.")
    for i in range(10):
        time.sleep(1)
        print(f"Task {task_id} progress: {i*10}%")
    print(f"Task {task_id} finished.")
    return {"task_id": task_id, "status": "completed", "result": "success"}