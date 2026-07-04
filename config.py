from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    ollama_base_url: str = Field(default="http://localhost:11434")
    model_name: str = Field(default="llama3.1:8b")
    temperature: float = Field(default=0.1)
    max_tokens: int = Field(default=2048)
    max_retries: int = Field(default=3)
    max_summary_words: int = Field(default=50)

    class Config:
        env_file = ".env"
        env_prefix = "AGENT_"


settings = Settings()
