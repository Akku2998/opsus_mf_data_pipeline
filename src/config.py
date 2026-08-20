import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    DATABASE_HOST = os.getenv("DATABASE_HOST", "localhost")
    DATABASE_PORT = int(os.getenv("DATABASE_PORT", "5432"))
    DATABASE_NAME = os.getenv("DATABASE_NAME", "worksample")
    DATABASE_USER = os.getenv("DATABASE_USER", "ws")
    DATABASE_PASSWORD = os.getenv("DATABASE_PASSWORD", "ws")


settings = Settings()