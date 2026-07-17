from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    All configuration is loaded from environment variables (.env).
    Never hardcode secrets here — see .env.example for required keys.
    """

    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    embedding_model: str = "all-MiniLM-L6-v2"
    kb_dir: str = "./knowledge_base"
    chroma_dir: str = "./chroma_store"
    database_url: str = "sqlite:///./appointments.db"
    allowed_origins: str = "http://localhost:3000"
    clinic_emergency_contact: str = "+92-300-0000000"
    session_secret: str = "dev-secret-change-me"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def allowed_origins_list(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]


settings = Settings()
