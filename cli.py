"""Command-line interface for the Binance Futures Testnet trading bot."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional

import requests
from binance.exceptions import BinanceAPIException, BinanceRequestException

from bot.client import MissingCredentialsError, create_futures_client, load_settings
from bot.logging_config import setup_logging
from bot.orders import build_order_payload, build_order_request, place_order
from bot.validators import ValidationError


PROJECT_ROOT = Path(__file__).resolve().parent
LOG_FILE = PROJECT_ROOT / "logs" / "trading.log"


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Place MARKET or LIMIT orders on Binance USD-M Futures Testnet."
    )
    parser.add_argument("--symbol", required=True, help="USDT-M futures symbol, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument("--order-type", required=True, help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="Order quantity, e.g. 0.001")
    parser.add_argument("--price", help="Limit price. Required only for LIMIT orders.")
    parser.add_argument(
        "--base-url",
        default=None,
        help="Binance Futures Testnet base URL. Defaults to https://testnet.binancefuture.com",
    )

    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and print the payload without sending an order.",
    )
    mode.add_argument(
        "--live",
        action="store_true",
        help="Force a real Binance Futures Testnet order. Requires .env credentials.",
    )
    return parser.parse_args(argv)


def print_json(title: str, data: dict) -> None:
    print(f"\n{title}")
    print(json.dumps(data, indent=2, sort_keys=True))


def main(argv: Optional[List[str]] = None) -> int:
    logger = setup_logging(LOG_FILE)
    args = parse_args(argv)

    dry_run_override = True if args.dry_run else False if args.live else None

    try:
        settings = load_settings(
            dry_run_override=dry_run_override,
            base_url_override=args.base_url,
        )
        order = build_order_request(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
        payload = build_order_payload(order)

        summary = {
            "symbol": order.symbol,
            "side": order.side,
            "orderType": order.order_type,
            "quantity": order.quantity,
            "price": order.price,
            "mode": "DRY_RUN" if settings.dry_run else "LIVE_TESTNET",
            "baseUrl": settings.base_url,
        }
        print_json("Order request summary:", summary)
        logger.info("Order request summary: %s", summary)

        client = None if settings.dry_run else create_futures_client(settings)
        response = place_order(
            client=client,
            payload=payload,
            dry_run=settings.dry_run,
            logger=logger,
        )

        print_json("Order response details:", response)
        if settings.dry_run:
            print("\nSuccess: dry run completed. No order was sent to Binance.")
        else:
            print("\nSuccess: Binance Futures Testnet order was placed.")
        return 0

    except ValidationError as exc:
        logger.error("Validation error: %s", exc)
        print(f"\nFailure: invalid input - {exc}", file=sys.stderr)
        return 2
    except MissingCredentialsError as exc:
        logger.error("Missing credentials: %s", exc)
        print(f"\nFailure: {exc}", file=sys.stderr)
        return 3
    except BinanceAPIException as exc:
        logger.exception("Binance API exception")
        print(f"\nFailure: Binance API error - {exc}", file=sys.stderr)
        return 4
    except BinanceRequestException as exc:
        logger.exception("Binance request exception")
        print(f"\nFailure: Binance request error - {exc}", file=sys.stderr)
        return 5
    except requests.RequestException as exc:
        logger.exception("Network exception")
        print(f"\nFailure: network error - {exc}", file=sys.stderr)
        return 6
    except Exception as exc:
        logger.exception("Unexpected exception")
        print(f"\nFailure: unexpected error - {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
