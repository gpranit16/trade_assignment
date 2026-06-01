"""Binance client and environment configuration."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from binance.client import Client
from dotenv import load_dotenv


TESTNET_BASE_URL = "https://testnet.binancefuture.com"
DEFAULT_RECV_WINDOW = 5000
PROJECT_ROOT = Path(__file__).resolve().parents[1]


class MissingCredentialsError(RuntimeError):
    """Raised when live trading is requested without API credentials."""


@dataclass(frozen=True)
class BinanceSettings:
    api_key: Optional[str]
    api_secret: Optional[str]
    base_url: str
    dry_run: bool

    @property
    def has_credentials(self) -> bool:
        return bool(self.api_key and self.api_secret)


def _read_bool(value: Optional[str]) -> Optional[bool]:
    if value is None or value.strip() == "":
        return None
    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "y", "on"}:
        return True
    if normalized in {"0", "false", "no", "n", "off"}:
        return False
    raise ValueError("BINANCE_DRY_RUN must be true, false, or omitted for auto mode.")


def load_settings(
    *,
    dry_run_override: Optional[bool] = None,
    base_url_override: Optional[str] = None,
) -> BinanceSettings:
    """Load .env settings and choose dry-run mode.

    Dry run is automatic when credentials are missing. With credentials present,
    the bot places live testnet orders unless the user explicitly forces dry run.
    """
    load_dotenv(dotenv_path=PROJECT_ROOT / ".env")

    api_key = os.getenv("BINANCE_API_KEY") or os.getenv("BINANCE_FUTURES_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET") or os.getenv("BINANCE_FUTURES_API_SECRET")
    base_url = (base_url_override or os.getenv("BINANCE_FUTURES_BASE_URL") or TESTNET_BASE_URL).rstrip("/")

    if dry_run_override is None:
        env_dry_run = _read_bool(os.getenv("BINANCE_DRY_RUN"))
        dry_run = env_dry_run if env_dry_run is not None else not bool(api_key and api_secret)
    else:
        dry_run = dry_run_override

    return BinanceSettings(
        api_key=api_key,
        api_secret=api_secret,
        base_url=base_url,
        dry_run=dry_run,
    )


def create_futures_client(settings: BinanceSettings) -> Client:
    """Create a python-binance client configured for USD-M Futures Testnet."""
    if not settings.has_credentials:
        raise MissingCredentialsError(
            "Missing BINANCE_API_KEY or BINANCE_API_SECRET. Add them to .env or use dry run."
        )

    client = Client(settings.api_key, settings.api_secret, testnet=True, ping=False)
    client.FUTURES_URL = f"{settings.base_url}/fapi"
    return client
