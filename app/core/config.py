from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
      DATABASE_URL: str
      JWT_SECRET_KEY: str
      JWT_ALGORITHM: str
      ACCESS_TOKEN_EXPIRE_MINUTES: int
      REFRESH_TOKEN_EXPIRE_DAYS: int
      ENVIRONMENT: str
      LINKEDIN_CLIENT_ID: str
      LINKEDIN_CLIENT_SECRET: str
      LINKEDIN_REDIRECT_URI: str
      LINKEDIN_SCOPES: str = "openid profile email"
      GOOGLE_API_KEY: str
      GROQ_API_KEY: str
      OPENAI_API_KEY: str

      model_config = SettingsConfigDict(
            env_file=".env",
            env_file_encoding="utf-8"
      )

settings = Settings()