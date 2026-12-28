"""Runtime configuration, read from environment variables.

Every setting has a sensible default so the server starts with only
`KITH_API_KEY` and `LLM_BASE_URL` set.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


def _env(name: str, default: str) -> str:
    return os.environ.get(name, default)


def _env_int(name: str, default: int) -> int:
    return int(os.environ.get(name, default))


def _env_float(name: str, default: float) -> float:
    return float(os.environ.get(name, default))


@dataclass
class Settings:
    # --- security -----------------------------------------------------------
    # Shared secret the Android app sends as "Authorization: Bearer <key>".
    api_key: str = field(default_factory=lambda: _env("KITH_API_KEY", "change-me"))

    # --- storage ------------------------------------------------------------
    # Put this on a RunPod network volume (/workspace or /runpod-volume) so
    # characters and memories survive pod restarts.
    data_dir: Path = field(default_factory=lambda: Path(_env("KITH_DATA_DIR", "./data")))

    # --- chat LLM (any OpenAI-compatible endpoint) --------------------------
    # Local vLLM in the same pod:      http://127.0.0.1:8001/v1
    # RunPod serverless vLLM worker:   https://api.runpod.ai/v2/<ENDPOINT_ID>/openai/v1
    llm_base_url: str = field(default_factory=lambda: _env("LLM_BASE_URL", "http://127.0.0.1:8001/v1"))
    llm_api_key: str = field(default_factory=lambda: _env("LLM_API_KEY", "EMPTY"))
    llm_model: str = field(default_factory=lambda: _env("LLM_MODEL", "chat-model"))
    # Optional separate (cheaper / more literal) model for memory bookkeeping.
    llm_utility_model: str = field(default_factory=lambda: _env("LLM_UTILITY_MODEL", ""))
    llm_temperature: float = field(default_factory=lambda: _env_float("LLM_TEMPERATURE", 0.85))
    llm_max_tokens: int = field(default_factory=lambda: _env_int("LLM_MAX_TOKENS", 600))
    llm_timeout_s: float = field(default_factory=lambda: _env_float("LLM_TIMEOUT_S", 180))

    # --- context budget -----------------------------------------------------
    context_tokens: int = field(default_factory=lambda: _env_int("CONTEXT_TOKENS", 12000))
    # Messages always kept verbatim at the end of the prompt.
    recent_messages: int = field(default_factory=lambda: _env_int("RECENT_MESSAGES", 30))

    # --- memory -------------------------------------------------------------
    embed_backend: str = field(default_factory=lambda: _env("EMBED_BACKEND", "sentence-transformers"))
    embed_model: str = field(default_factory=lambda: _env("EMBED_MODEL", "BAAI/bge-small-en-v1.5"))
    memory_top_k: int = field(default_factory=lambda: _env_int("MEMORY_TOP_K", 12))
    memory_min_similarity: float = field(default_factory=lambda: _env_float("MEMORY_MIN_SIMILARITY", 0.25))
    memory_dedupe_similarity: float = field(default_factory=lambda: _env_float("MEMORY_DEDUPE_SIMILARITY", 0.92))
    memory_recency_half_life_h: float = field(default_factory=lambda: _env_float("MEMORY_HALF_LIFE_H", 96))
    # Weights of the retrieval score (similarity, importance, recency).
    memory_w_similarity: float = field(default_factory=lambda: _env_float("MEMORY_W_SIM", 0.6))
    memory_w_importance: float = field(default_factory=lambda: _env_float("MEMORY_W_IMP", 0.25))
    memory_w_recency: float = field(default_factory=lambda: _env_float("MEMORY_W_REC", 0.15))
    # Messages per summary chunk, and how many summaries of one level are
    # allowed before they are folded into a summary of the next level.
    summary_chunk: int = field(default_factory=lambda: _env_int("SUMMARY_CHUNK", 20))
    summary_fanout: int = field(default_factory=lambda: _env_int("SUMMARY_FANOUT", 4))
    # Write "reflections" (higher-level insights) every N assistant replies.
    reflect_every: int = field(default_factory=lambda: _env_int("REFLECT_EVERY", 40))

    # --- images -------------------------------------------------------------
    # "local": diffusers in this process (needs a GPU)
    # "runpod": RunPod serverless endpoint running image_worker/handler.py
    # "none": disabled
    image_backend: str = field(default_factory=lambda: _env("IMAGE_BACKEND", "local"))
    image_base_model: str = field(default_factory=lambda: _env("IMAGE_BASE_MODEL", "stabilityai/stable-diffusion-xl-base-1.0"))
    image_runpod_endpoint: str = field(default_factory=lambda: _env("IMAGE_RUNPOD_ENDPOINT", ""))
    runpod_api_key: str = field(default_factory=lambda: _env("RUNPOD_API_KEY", ""))
    lora_dir: Path = field(default_factory=lambda: Path(_env("KITH_LORA_DIR", "./data/loras")))

    @property
    def utility_model(self) -> str:
        return self.llm_utility_model or self.llm_model

    @property
    def db_path(self) -> Path:
        return self.data_dir / "kith.sqlite3"

    @property
    def media_dir(self) -> Path:
        return self.data_dir / "media"

    def ensure_dirs(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.media_dir.mkdir(parents=True, exist_ok=True)
        self.lora_dir.mkdir(parents=True, exist_ok=True)


settings = Settings()
