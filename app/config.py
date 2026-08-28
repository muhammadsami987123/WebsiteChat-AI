import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    APP_NAME: str = "WebsiteChat AI"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change-this-secret-key-in-production")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    # Crawl limits
    MAX_PAGES: int = int(os.getenv("MAX_PAGES", "20"))
    MAX_CONTENT_SIZE: int = int(os.getenv("MAX_CONTENT_SIZE", "500000"))  # 500KB
    CRAWL_TIMEOUT: int = int(os.getenv("CRAWL_TIMEOUT", "30"))
    REQUEST_TIMEOUT: int = int(os.getenv("REQUEST_TIMEOUT", "15"))

    # Data paths
    DATA_DIR: str = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
    USERS_FILE: str = os.path.join(DATA_DIR, "users.json")
    WEBSITES_FILE: str = os.path.join(DATA_DIR, "websites.json")
    CONVERSATIONS_FILE: str = os.path.join(DATA_DIR, "conversations.json")
    SESSIONS_FILE: str = os.path.join(DATA_DIR, "sessions.json")

    # Session
    SESSION_MAX_AGE: int = 86400 * 7  # 7 days


settings = Settings()
