from typing import Optional
from sqlalchemy.engine import URL
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from engines.contracts.settings import get_settings

class DataBaseConnectionManager:
    def __init__(self) -> None:
        self._settings = get_settings()
        self._async_engine: Optional[AsyncEngine] = None
        self._async_session_factory: Optional[async_sessionmaker[AsyncSession]] = None

    def get_async_engine(self) -> AsyncEngine:
        if self._async_engine is None:
            self._async_engine = create_async_engine(
                url=self._build_db_url(),
                echo=False,
            )
        return self._async_engine

    def get_async_session_factory(self) -> async_sessionmaker[AsyncSession]:
        if self._async_session_factory is None:
            self._async_session_factory = async_sessionmaker(
                self.get_async_engine(),
                expire_on_commit=False,
            )
        return self._async_session_factory

    async def dispose_engine(self) -> None:
        self._async_session_factory = None
        if self._async_engine is not None:
            try:
                await self._async_engine.dispose()
            finally:
                self._async_engine = None

    def _build_db_url(self) -> URL:
        settings = get_settings()
        return URL.create(
            drivername="mysql+aiomysql",
            username=settings.DB_USER,
            password=settings.DB_PASSWORD,
            host=settings.DB_HOST,
            port=settings.DB_PORT,
            database=settings.DB_NAME,
        )

connection_manager = DataBaseConnectionManager()
