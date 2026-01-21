from pydantic.v1 import BaseSettings
from typing import List


class Settings(BaseSettings):
    DB_URL:str
    SUPABASE_DATABASE_URL:str
    SUPABASE_URL: str
    SUPABASE_SECRET_KEY: str
    API_PRIFIX : str = '/api'
    CALLBACK_URL:str
    RESET_PASSWORD_URL:str


    class Config:
        env_file = '.env'

settings = Settings()