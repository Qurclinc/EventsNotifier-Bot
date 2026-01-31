import os

from dotenv import load_dotenv
from pathlib import Path
from pydantic_settings import BaseSettings

env_filepath = Path(__file__).parent.parent.parent.joinpath(".env")
print(env_filepath)
load_dotenv(env_filepath)

class Settings(BaseSettings):
    IS_PRODUCTION: bool = False
    
    TOKEN: str
    
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_HOST: str
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str
    
    REDIS_USER: str
    REDIS_USER_PASSWORD: str
    REDIS_PASSWORD: str
    
    @property
    def POSTGRES_URI(self) -> str:
        host = self.POSTGRES_HOST if self.IS_PRODUCTION else "localhost"
        
        return (
            f"postgresql+asyncpg://"
            f"{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{host}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )
        
    @property
    def ALEMBIC_POSTGRES_URI(self) -> str:
        host = self.POSTGRES_HOST if self.IS_PRODUCTION else "localhost"
        
        return (
            f"postgresql+psycopg://"
            f"{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{host}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )
    
    class Config:
        env_file = env_filepath
        case_sensitive = True
    
settings = Settings()