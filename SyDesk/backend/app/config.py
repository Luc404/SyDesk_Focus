from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator

PLACEHOLDERS_PROIBIDOS = {
    "changeme", "sua-chave-secreta", "secret", "troque-me",
    "troque-por-uma-chave-aleatoria-longa",
}

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # Autenticação
    SECRET_KEY: str = ""
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 10080
    SESSION_COOKIE_NAME: str = "sydesk_access"
    REFRESH_COOKIE_NAME: str = "sydesk_refresh"
    AUTH_COOKIE_SECURE: bool = False
    SESSION_COOKIE_SAMESITE: str = "lax"

    # Banco
    DATABASE_URL: str = "sqlite:///./sydesk.db"

    # Recuperação de senha
    PASSWORD_RESET_EXPIRE_MINUTES: int = 120
    SENHA_MINIMO_CARACTERES: int = 6
    FRONTEND_URL: str = "http://localhost:4200"

    # Seed/admin
    ADMIN_EMAIL: str = "admin@sydesk.com"
    ADMIN_PASSWORD: str = ""
    MASTER_KEY: str = ""

    # Rede
    CORS_ORIGINS: str = "http://localhost:4200"
    WS_ALLOWED_ORIGINS: str = ""

    # Rate limit
    REDIS_URL: str = ""

    # SMTP
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = ""
    SMTP_USE_TLS: bool = True
    SMTP_USE_SSL: bool = False

    # IA
    AI_ENABLED: bool = True
    AI_API_KEY: str = ""
    AI_BASE_URL: str = "https://api.groq.com/openai/v1"
    AI_MODEL_PRIORIDADE: str = ""
    AI_MODEL_CHAT: str = ""
    AI_TIMEOUT_SECONDS: float = 12
    AI_MAX_TOKENS_PRIORIDADE: int = 200
    AI_MAX_TOKENS_CHAT: int = 600
    AI_TEMPERATURE: float = 0.1
    AI_TEMPERATURE_CHAT: float = 0.5
    AI_CHAT_MAX_HISTORICO: int = 10
    AI_CHAT_MAX_CARACTERES: int = 2000
    AI_CHAT_MAX_POR_HORA: int = 30

    @field_validator("SECRET_KEY")
    @classmethod
    def validar_secret_key(cls, v: str) -> str:
        valor = (v or "").strip()
        if not valor:
            raise ValueError("SECRET_KEY é obrigatória e não pode ser vazia.")
        if valor.lower() in PLACEHOLDERS_PROIBIDOS or len(valor) < 16:
            raise ValueError(
                "SECRET_KEY inválida: use uma chave aleatória longa "
                "(ex.: python -c \"import secrets; print(secrets.token_urlsafe(64))\")."
            )
        return valor

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def ws_allowed_origins(self) -> list[str]:
        origens = [o.strip() for o in self.WS_ALLOWED_ORIGINS.split(",") if o.strip()]
        return origens or self.cors_origins

settings = Settings()
