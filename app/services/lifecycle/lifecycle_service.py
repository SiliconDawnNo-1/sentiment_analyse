from engines.host_agent.host_service import HostService
from engines.common.research_tasks import research_task_manager
from loguru import logger

class AppLifecycleManager:

    def __init__(self, host_service: HostService | None = None) -> None:
        if host_service is None:
            host_service = HostService()
        self.host_service = host_service

    def register(self) -> None:
        logger.info("AppLifecycleManager: 开始注册Host后台组件")
        self.host_service.register_discussion_buffer()
        self.host_service.register_host_listener()
        logger.info("AppLifecycleManager: Host相关后台服务全部启动完成")

    async def shutdown(self) -> None:
        logger.info("AppLifecycleManager: 开始执行Host组件shutdown")
        self.host_service.stop_host_listener()
        self.host_service.stop_discussion_buffer()
        await research_task_manager.cancel_all_tasks()
        logger.info("AppLifecycleManager: Host组件shutdown完成")
