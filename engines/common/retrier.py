import asyncio
from functools import wraps

from loguru import logger

class RetryConfig:
    max_retries: int = 3
    init_delay: float = 1.0
    max_delay: float = 60.0
    backoff_factor: float = 2.0

    def _get_delay(self, attempt: int) -> float:
        return min(self.init_delay * (self.backoff_factor ** attempt), self.max_delay)

    def _is_no_retrable(self, exc: Exception) -> bool:
        status_code = getattr(exc, 'status_code', None)
        if status_code is None:
            resp = getattr(exc, 'response', None)
            status_code = getattr(resp, 'status_code', None)
        return isinstance(status_code, int) and 400 <= status_code < 500 and status_code != 429

    def get_retry_delay(self,
                        fun_name: str,
                        attempt: int,
                        exc: Exception) -> float | None:
        if self._is_no_retrable(exc) or attempt >= self.max_retries:
            return None

        delay = self._get_delay(attempt)

        current_try = attempt + 1
        next_try = current_try + 1
        logger.warning(f"函数 {fun_name} 第 {current_try} 次尝试失败: {exc}")
        logger.info(f"将在 {delay:.1f} 秒后进行第 {next_try} 次尝试...")

        return delay

retry_config = RetryConfig()

def with_retry(func):
    if not asyncio.iscoroutinefunction(func):
        raise TypeError(
            "重试装饰器只能装饰 async 函数,"
            f"得到的是同步函数 {func.__name__}"
        )

    @wraps(func)
    async def wrapper(*args, **kwargs):
        for attempt in range(retry_config.max_retries + 1):
            try:
                return await func(*args, **kwargs)
            except Exception as exc:
                delay = retry_config.get_retry_delay(func.__name__, attempt, exc)
                if delay is None:
                    raise exc
                await asyncio.sleep(delay)
    return wrapper

if __name__ == "__main__":
    @with_retry
    async def demo_test_llm():
        print("调用llm")
        raise Exception("模拟调用失败")

    asyncio.run(demo_test_llm())
