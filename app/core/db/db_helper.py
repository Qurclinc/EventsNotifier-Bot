from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from core.config import settings

class DatabaseHelper:
    def __init__(self):
        self.engine = create_async_engine(
            settings.POSTGRES_URI,
            debug=not(settings.IS_PRODUCTION)
        )
        
        self.session_factory = async_sessionmaker(
            bind=self.engine,
            autoflush=False,
            expire_on_commit=False
        )
        
    async def get_session(self):
        async with self.session_factory() as session:
            yield session