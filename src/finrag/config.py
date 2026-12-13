from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str
    chunk_words: int = 300
    # chunk_overlap: int = 50
    chunk_overlap: int = Field(default=50, ge=0)    # Field(...) attaches extra rules to a field.



