# Binance Futures Testnet Trading Bot

A modular Python command-line trading bot for Binance USD-M Futures Testnet. It supports `MARKET` and `LIMIT` orders, `BUY` and `SELL` sides, input validation, structured logging, and a safe dry-run mode for development without API keys.

The bot uses `python-binance`, reads credentials from `.env`, targets `https://testnet.binancefuture.com`, and can place real Futures Testnet orders as soon as valid credentials are added.

## Project Structure

```text
trading_bot/
|-- bot/
|   |-- __init__.py
|   |-- client.py
|   |-- orders.py
|   |-- validators.py
|   `-- logging_config.py
|-- logs/
|   `-- trading.log
|-- cli.py
|-- .env.example
|-- requirements.txt
|-- README.md
`-- .gitignore
```

## Features

- Binance USD-M Futures Testnet support
- `MARKET` and `LIMIT` orders
- `BUY` and `SELL` sides
- `argparse` CLI
- Automatic dry-run mode when credentials are missing
- Request, response, and error logging to `logs/trading.log`
- Validation for symbol, side, order type, quantity, and limit price
- Clear success and failure messages

## Installation

```bash
cd trading_bot
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

On macOS/Linux, activate the virtual environment with:

```bash
source .venv/bin/activate
```

## Environment Setup

Create a `.env` file from the example:

```bash
copy .env.example .env
```

On macOS/Linux:

```bash
cp .env.example .env
```

For dry-run development, the credentials can stay empty:

```env
BINANCE_API_KEY=
BINANCE_API_SECRET=
BINANCE_FUTURES_BASE_URL=https://testnet.binancefuture.com
```

For real Binance Futures Testnet orders, add your valid testnet credentials:

```env
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
BINANCE_FUTURES_BASE_URL=https://testnet.binancefuture.com
```

Dry-run behavior is automatic:

- Missing credentials: dry run
- Credentials present: live Futures Testnet order
- `--dry-run`: force dry run
- `--live`: force live mode and fail if credentials are missing

## Binance Futures Testnet Setup

1. Open the Binance Futures Testnet: https://testnet.binancefuture.com
2. Sign in with a Binance-compatible account flow.
3. Create API credentials for the Futures Testnet.
4. Add the API key and secret to `.env`.
5. Keep the base URL set to `https://testnet.binancefuture.com`.
6. Make sure your testnet account has test USDT before placing orders.

## Example Commands

Dry-run market buy:

```bash
python cli.py --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.001 --dry-run
```

Dry-run limit sell:

```bash
python cli.py --symbol BTCUSDT --side SELL --order-type LIMIT --quantity 0.001 --price 70000 --dry-run
```

Automatic mode. This is dry run without credentials and live testnet with credentials:

```bash
python cli.py --symbol ETHUSDT --side BUY --order-type MARKET --quantity 0.01
```

Force live testnet mode:

```bash
python cli.py --symbol BTCUSDT --side BUY --order-type LIMIT --quantity 0.001 --price 65000 --live
```

## CLI Arguments

| Argument | Required | Description |
| --- | --- | --- |
| `--symbol` | Yes | USDT-M futures symbol, for example `BTCUSDT` |
| `--side` | Yes | `BUY` or `SELL` |
| `--order-type` | Yes | `MARKET` or `LIMIT` |
| `--quantity` | Yes | Positive decimal quantity |
| `--price` | Only for `LIMIT` | Positive decimal limit price |
| `--dry-run` | No | Validate and print payload without sending an order |
| `--live` | No | Force live Futures Testnet order |
| `--base-url` | No | Override the Futures Testnet base URL |

## Logging

Logs are written to:

```text
logs/trading.log
```

The bot logs:

- Order request summaries
- Binance request payloads
- Dry-run responses
- Binance API responses
- Validation errors
- Missing credential errors
- Network and unexpected exceptions

## Error Handling

The CLI handles:

- Missing API credentials in live mode
- Invalid input
- Binance API exceptions
- Binance request exceptions
- Network failures
- Unexpected exceptions

Each failure prints a clear message and writes details to `logs/trading.log`.

## Assumptions

- This project is for Binance USD-M Futures Testnet only.
- Symbols are expected to be USDT-M symbols ending in `USDT`.
- `LIMIT` orders use `timeInForce=GTC`.
- Credentials are not available during development, so dry-run mode must work out of the box.
- Adding valid credentials later should be enough to place real testnet orders without code changes.

## Limitations

- This bot only places single `MARKET` or `LIMIT` orders.
- It does not implement strategy logic, leverage changes, stop-loss, take-profit, or order cancellation.
- Dry-run mode performs local validation and payload construction but does not verify exchange filters such as minimum notional, tick size, or step size.
- Real testnet orders can still fail if Binance rejects the symbol, quantity precision, price precision, account balance, permissions, or rate limits.

## References

- Binance USD-M Futures new order endpoint: https://developers.binance.com/docs/derivatives/usds-margined-futures/trade/rest-api/New-Order
- python-binance testnet usage: https://python-binance.readthedocs.io/en/v1.0.29/overview.html#using-the-spot-futures-or-vanilla-options-testnet
