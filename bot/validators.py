"""Input validation helpers for order requests."""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from typing import Optional


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{6,20}$")


class ValidationError(ValueError):
    """Raised when user supplied order data is invalid."""


def validate_symbol(symbol: str) -> str:
    normalized = (symbol or "").strip().upper()
    if not normalized:
        raise ValidationError("symbol is required.")
    if not SYMBOL_PATTERN.fullmatch(normalized):
        raise ValidationError(
            "symbol must contain 6-20 uppercase letters/numbers, for example BTCUSDT."
        )
    if not normalized.endswith("USDT"):
        raise ValidationError("symbol must be a USDT-M futures symbol ending in USDT.")
    return normalized


def validate_side(side: str) -> str:
    normalized = (side or "").strip().upper()
    if normalized not in VALID_SIDES:
        raise ValidationError("side must be BUY or SELL.")
    return normalized


def validate_order_type(order_type: str) -> str:
    normalized = (order_type or "").strip().upper()
    if normalized not in VALID_ORDER_TYPES:
        raise ValidationError("order_type must be MARKET or LIMIT.")
    return normalized


def _parse_positive_decimal(value: object, field_name: str) -> Decimal:
    try:
        parsed = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValidationError(f"{field_name} must be a positive decimal number.") from None

    if not parsed.is_finite():
        raise ValidationError(f"{field_name} must be a finite decimal number.")
    if parsed <= 0:
        raise ValidationError(f"{field_name} must be greater than zero.")
    return parsed


def decimal_to_api_string(value: Decimal) -> str:
    """Return a Binance-friendly decimal string without scientific notation."""
    return format(value.normalize(), "f")


def validate_quantity(quantity: object) -> str:
    return decimal_to_api_string(_parse_positive_decimal(quantity, "quantity"))


def validate_price(price: Optional[object], order_type: str) -> Optional[str]:
    if order_type == "LIMIT" and price is None:
        raise ValidationError("price is required for LIMIT orders.")
    if order_type == "MARKET":
        if price is not None:
            raise ValidationError("price is only allowed for LIMIT orders.")
        return None
    return decimal_to_api_string(_parse_positive_decimal(price, "price"))
