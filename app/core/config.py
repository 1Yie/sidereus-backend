import os
from pathlib import Path
from typing import List, Optional

from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent.parent

env_path = BASE_DIR / ".env"
load_dotenv(dotenv_path=env_path)

class Settings(BaseSettings):
    PROJECT_NAME: str = "AI Resume Analyzer"
    API_V1_STR: str = "/api/v1"

    DASHSCOPE_API_KEY: str = os.getenv("DASHSCOPE_API_KEY", "")

    BACKEND_CORS_ORIGINS: List[str] = ["*"]

    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", 6379))
    REDIS_PASSWORD: Optional[str] = os.getenv("REDIS_PASSWORD") or None
    REDIS_DB: int = int(os.getenv("REDIS_DB", 0))
    USE_CACHE: bool = os.getenv("USE_CACHE", "False").lower() == "true"

    model_config = SettingsConfigDict(
        case_sensitive=True,
        env_file=str(env_path)
    )

settings = Settings()

print(f"--- 启动环境检查 ---")
print(f"项目根目录: {BASE_DIR}")
print(f".env 路径: {env_path}")
print(f".env 是否存在: {env_path.exists()}")
if settings.DASHSCOPE_API_KEY:
    print(f"API Key 状态: 已加载 (前缀: {settings.DASHSCOPE_API_KEY[:6]})")
else:
    print(f"API Key 状态: ❌ 未加载")
print(f"-------------------")