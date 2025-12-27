from pydantic_settings import BaseSettings
from pydantic import ConfigDict
from typing import List

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/smarthire"
    
    # JWT
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Redis (optionnel)
    REDIS_URL: str = "redis://localhost:6379"
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:3001",
    ]
    
    # API Keys (optionnel)
    OPENAI_API_KEY: str = ""
    
    # Scraping configuration
    SCRAPING_MAX_OFFERS: int = 100  # Nombre maximum d'offres par scraping (augmenté pour avoir plus de nouvelles offres)
    SCRAPING_DELAY: float = 2.0  # Délai entre requêtes (secondes)
    SCRAPING_TIMEOUT: int = 30  # Timeout des requêtes (secondes)
    SCRAPING_RETRY_ATTEMPTS: int = 3  # Nombre de tentatives en cas d'erreur
    
    # Background scraping configuration
    AUTO_SCRAPING_ENABLED: bool = True  # Activer le scraping automatique au démarrage
    SCRAPING_INTERVAL_HOURS: int = 6  # Intervalle entre chaque scraping (en heures)

    # Local AI (Ollama)
    OLLAMA_HOST: str = "http://localhost:11434"
    LOCAL_AI_MODEL: str = "llama3.2:3b"
    
    # Configuration Pydantic 2.x
    model_config = ConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra='ignore'  # IMPORTANT: Ignore les champs extras du .env
    )

settings = Settings()


