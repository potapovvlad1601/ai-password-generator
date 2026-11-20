from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.exceptions import AIConfigurationError


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    app_name: str = "AI Password Generator"
    anthropic_model: str = "claude-sonnet-4-5"

    anthropic_api_key: SecretStr | None = None
    anthropic_timeout: float = 30.0

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    def get_anthropic_api_key(self) -> str:
        if self.anthropic_api_key is None:
            raise AIConfigurationError(
                "Anthropic API key is not configured."
            )

        return self.anthropic_api_key.get_secret_value()


settings = Settings()
