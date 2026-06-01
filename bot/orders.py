"""Order payload construction and execution."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from binance.client import Client

from .client import DEFAULT_RECV_WINDOW
from .validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)


@dataclass(frozen=True)
class OrderRequest:
    symbol: str
    side: str
    order_type: str
    quantity: str
    price: Optional[str] = None


def build_order_request(
    *,
    symbol: str,
    side: str,
    order_type: str,
    quantity: object,
    price: Optional[object] = None,
) -> OrderRequest:
    normalized_order_type = validate_order_type(order_type)
    normalized_price = validate_price(price, normalized_order_type)

    return OrderRequest(
        symbol=validate_symbol(symbol),
        side=validate_side(side),
        order_type=normalized_order_type,
        quantity=validate_quantity(quantity),
        price=normalized_price,
    )


def build_order_payload(order: OrderRequest) -> Dict[str, Any]:
    payload: Dict[str, Any] = {
        "symbol": order.symbol,
        "side": order.side,
        "type": order.order_type,
        "quantity": order.quantity,
        "newOrderRespType": "RESULT",
        "recvWindow": DEFAULT_RECV_WINDOW,
    }

    if order.order_type == "LIMIT":
        payload["timeInForce"] = "GTC"
        payload["price"] = order.price

    return payload


def place_order(
    *,
    client: Optional[Client],
    payload: Dict[str, Any],
    dry_run: bool,
    logger,
) -> Dict[str, Any]:
    logger.info("Order request payload: %s", payload)

    if dry_run:
        response = {
            "dryRun": True,
            "status": "VALIDATED",
            "endpoint": "POST /fapi/v1/order",
            "message": "Dry run only. No request was sent to Binance.",
            "payload": payload,
            "validatedAt": datetime.now(timezone.utc).isoformat(),
        }
        logger.info("Dry-run response: %s", response)
        return response

    if client is None:
        raise RuntimeError("A Binance client is required for live orders.")

    response = client.futures_create_order(**payload)
    logger.info("Binance order response: %s", response)
    return response
