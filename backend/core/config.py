from pydantic_settings import BaseSettings
from pydantic import field_validator

# without something like dotenv, will the env populate these variables?

class Settings(BaseSettings):
  GOOGLE_CLIENT_ID: str
  GOOGLE_CLIENT_SECRET: str
  GOOGLE_REDIRECT_URI: str
  SECRET_KEY: str

  SQLITE_FILENAME: str = "auth_pl_database.db"
  DATABASE_URL: str = f"sqlite:///{SQLITE_FILENAME}"
  ALLOWED_ORIGINS: str = ""

  @field_validator("ALLOWED_ORIGINS")
  def validate_allowed_origins(cls, v: str) -> list[str]:
    return v.split(",") if v else []

  class Config:
    env_file = ".env"
    env_file_encoding = "utf-8"
    case_sensitive = True

settings = Settings()