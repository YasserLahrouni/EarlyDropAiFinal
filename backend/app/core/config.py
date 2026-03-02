from pydantic_settings import BaseSettings
from pydantic import ConfigDict
import os
from dotenv import load_dotenv

# Charge explicitement le fichier .env
load_dotenv()

class Settings(BaseSettings):
    PROJECT_NAME: str = "EarlyDrop AI"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "Système de Prédiction du Risque d'Abandon Scolaire"
    DATABASE_URL: str = "sqlite:///./earlydrop.db"
    SECRET_KEY: str = "ma-cle-secrete-ultra-longue-123456789-xyz"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ENVIRONMENT: str = "development"
    
    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

# Crée une instance des settings
settings = Settings()
