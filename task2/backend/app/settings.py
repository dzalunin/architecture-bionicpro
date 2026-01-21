from typing import List
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        case_sensitive=True
    )
    
    LOG_LEVEL: str = Field('INFO', validate_default=False)
    PROTHETIC_ROLE: str = Field("prothetic_user", validate_default=False)
    CLICKHOUSE_HOST: str = Field("localhost", validate_default=False)
    CLICKHOUSE_PORT: str = Field("9000", validate_default=False)
    CLICKHOUSE_USER: str = Field("airflow", validate_default=False)
    CLICKHOUSE_PASSWORD: str = Field("airflow", validate_default=False)
    CLICKHOUSE_DB: str = Field("bionicpro", validate_default=False)
    ALLOWED_ORIGINS: List[str] = Field(default=["http://localhost:3000", "http://localhost:8000"])    
    JWT_ISSUER_URL: str = Field("http://localhost:8080", validate_default=False)
    JWKS_BASE_URL: str = Field("http://localhost:8080", validate_default=False)
    REALM: str = Field("reports-realm", validate_default=False)
    CLIENT_ID: str = Field("reports-frontend", validate_default=False)
    JWT_ALGORITHM: str = Field("RS256", validate_default=False)
settings = Settings()
