import threading
import functools

def timeout_thread(seconds: int):
    """
    一个装饰器，用于限制函数在单独线程中的执行时间。
    如果在指定时间内未完成，则抛出 TimeoutError。
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            result_container = []
            exception_container = []

            def target():
                try:
                    result = func(*args, **kwargs)
                    result_container.append(result)
                except Exception as e:
                    exception_container.append(e)

            thread = threading.Thread(target=target)
            thread.daemon = True  # 设置为守护线程，主线程退出时子线程也会退出
            thread.start()
            thread.join(timeout=seconds)

            if thread.is_alive():
                # 超时，抛出异常
                raise TimeoutError(
                    f"Function '{func.__name__}' timed out after {seconds} seconds."
                )
            else:
                if exception_container:
                    raise exception_container[0]
                return result_container[0] if result_container else None

        return wrapper

    return decorator