import os
from dataclasses import dataclass


def _as_bool(value: str, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class AppConfig:
    app_name: str
    app_env: str
    app_host: str
    app_port: int
    log_level: str
    prompt_version: str
    model_version: str
    fallback_message: str
    request_timeout_seconds: int


def load_config() -> AppConfig:
    return AppConfig(
        app_name=os.getenv("APP_NAME", "Phase 7 - Production Readiness API"),
        app_env=os.getenv("APP_ENV", "development"),
        app_host=os.getenv("APP_HOST", "127.0.0.1"),
        app_port=int(os.getenv("APP_PORT", "8000")),
        log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
        prompt_version=os.getenv("PROMPT_VERSION", "v1.0.0"),
        model_version=os.getenv("MODEL_VERSION", "groq/llama-3.1-8b-instant"),
        fallback_message=os.getenv(
            "FALLBACK_MESSAGE",
            "We could not generate AI recommendations right now. Showing deterministic fallback results.",
        ),
        request_timeout_seconds=int(os.getenv("REQUEST_TIMEOUT_SECONDS", "30")),
    )


def is_debug_mode() -> bool:
    return _as_bool(os.getenv("DEBUG", "false"), default=False)
