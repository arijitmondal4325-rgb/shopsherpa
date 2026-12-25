import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # Application
    APP_NAME: str = "ShopSherpa"
    DEBUG: bool = os.getenv("DEBUG", "True") == "True"
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "shopsherpa-dev-key-change-for-production")
    ALGORITHM: str = "Argon2id"
    SESSION_COOKIE_NAME: str = "shopsherpa_session"
    ACCESS_TOKEN_EXPIRE_HOURS: int = 10
    
    # Database - SQLite for demo, PostgreSQL for production
    # For production: postgresql+asyncpg://user:pass@host:port/db
    # For demo: sqlite+aiosqlite:///./shopsherpa_demo.db
    POSTGRES_URL: str = os.getenv("POSTGRES_URL", "")
    DATABASE_URL: str = POSTGRES_URL
        
    
    
    
    # AWS / Object Storage
    S3_ENDPOINT: str = os.getenv("S3_ENDPOINT", "http://localhost:9000")
    S3_BUCKET: str = os.getenv("S3_BUCKET", "shopsherpa-files")
    
    # AI
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    AI_DAILY_LIMIT_RUPEES: float = float(os.getenv("AI_DAILY_LIMIT_RUPEES", "1000"))
    AI_COST_PER_TOKEN: float = float(os.getenv("AI_COST_PER_TOKEN", "0.001"))
    
    # Limits
    RATE_LIMIT_PER_MINUTE: int = int(os.getenv("RATE_LIMIT_PER_MINUTE", "120"))
    AI_RATE_LIMIT_PER_MINUTE: int = int(os.getenv("AI_RATE_LIMIT_PER_MINUTE", "10"))
    MAX_OPEN_QUOTES_PER_PROFILE: int = int(
        os.getenv("MAX_OPEN_QUOTES_PER_PROFILE", "5")
    )
    AGENT_CALL_LIMIT_PER_MINUTE: int = int(
        os.getenv("AGENT_CALL_LIMIT_PER_MINUTE", "60")
    )