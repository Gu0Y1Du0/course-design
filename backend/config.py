"""config.py — 应用配置管理

使用 pydantic-settings 从环境变量 / .env 文件加载配置。
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用配置"""

    # 数据库 — SQLite 开发 / PostgreSQL 生产
    DATABASE_URL: str = "sqlite+aiosqlite:///./course_design.db"

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:3000"]

    # 服务
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
