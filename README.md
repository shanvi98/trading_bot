# Binance Futures Testnet Trading Bot

A Python application for placing orders on Binance Futures Testnet (USDT-M perpetual contracts).

## Features

- **Order Types**: Market, Limit, Stop-Market, and Stop-Limit orders
- **Order Sides**: BUY and SELL support
- **Account Management**: View balance and open positions
- **Structured Code**: Separated client/API layer and CLI layer
- **Logging**: Comprehensive logging to files with timestamps
- **Error Handling**: Proper validation and API error handling

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package initialization
│   ├── client.py             # Binance client wrapper
│   ├── orders.py             # Order placement logic
│   ├── validators.py         # Input validation
│   └── logging_config.py     # Logging configuration
├── cli.py                    # CLI entry point
├── logs/                     # Log files directory (auto-created)
├── README.md
└── requirements.txt
```

## Prerequisites

- Python 3.8 or higher
- Binance Futures Testnet account

## Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd trading_bot
```

### 2. Create a virtual environment (recommended)

```bash
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
# or
.\venv\Scripts\activate   # On Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Get Binance Futures Testnet API credentials

1. Go to [Binance Futures Testnet](https://testnet.binancefuture.com/)
2. Register or log in
3. Generate API keys from the API Management section

### 5. Set environment variables

```bash
export BINANCE_API_KEY="your_testnet_api_key"
export BINANCE_API_SECRET="your_testnet_api_secret"
```

Or create a `.env` file (not recommended for production):
```
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
```

## Usage

### Test API Connectivity

```bash
python cli.py test
```

### Check Account Balance

```bash
python cli.py balance
```

### View Open Positions

```bash
python cli.py positions
```

### View Open Orders

```bash
python cli.py orders
python cli.py orders --symbol BTCUSDT
```

### Place Orders

#### Market Order (BUY)

```bash
python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

#### Market Order (SELL)

```bash
python cli.py order --symbol BTCUSDT --side SELL --type MARKET --quantity 0.001
```

#### Limit Order

```bash
python cli.py order --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 50000
```

#### Stop-Market Order (Bonus Feature)

```bash
python cli.py order --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 40000
```

#### Stop-Limit Order (Bonus Feature)

```bash
python cli.py order --symbol BTCUSDT --side SELL --type STOP --quantity 0.001 --price 39000 --stop-price 40000
```

### Cancel an Order

```bash
python cli.py cancel --symbol BTCUSDT --order-id 123456789
```

### Command Help

```bash
python cli.py --help
python cli.py order --help
```

## CLI Arguments

### Order Command

| Argument | Short | Required | Description |
|----------|-------|----------|-------------|
| `--symbol` | `-s` | Yes | Trading pair (e.g., BTCUSDT) |
| `--side` | `-S` | Yes | BUY or SELL |
| `--type` | `-t` | Yes | MARKET, LIMIT, STOP, STOP_MARKET |
| `--quantity` | `-q` | Yes | Order quantity |
| `--price` | `-p` | For LIMIT/STOP | Limit price |
| `--stop-price` | `-sp` | For STOP orders | Stop trigger price |

## Example Output

### Market Order

```
╔══════════════════════════════════════════════════════════════╗
║       Binance Futures Testnet Trading Bot v1.0.0             ║
║                   USDT-M Perpetual                           ║
╚══════════════════════════════════════════════════════════════╝

ℹ️  INFO: Processing order request...

──────────────────────────────────────────────────
  ORDER REQUEST
──────────────────────────────────────────────────
  Symbol              : BTCUSDT
  Side                : BUY
  Type                : MARKET
  Quantity            : 0.001
──────────────────────────────────────────────────

──────────────────────────────────────────────────
  ORDER RESPONSE
──────────────────────────────────────────────────
  Order Id            : 123456789
  Symbol              : BTCUSDT
  Side                : BUY
  Type                : MARKET
  Status              : FILLED
  Quantity            : 0.001
  Executed Qty        : 0.001
  Price               : 0
  Avg Price           : 67542.50
──────────────────────────────────────────────────

✅ SUCCESS: Order placed successfully! Order ID: 123456789
```

## Logging

All API requests, responses, and errors are logged to files in the `logs/` directory.

Log files are named with timestamps: `YYYY-MM-DD_HH-MM-SS.log`

Log format:
```
2024-01-15 10:30:45 | INFO     | trading_bot | place_order:125 | Placing MARKET BUY order for BTCUSDT
2024-01-15 10:30:45 | DEBUG    | trading_bot | _request:85 | API Request: POST https://testnet.binancefuture.com/fapi/v1/order
2024-01-15 10:30:46 | DEBUG    | trading_bot | _request:98 | API Response Status: 200
```

## Error Handling

The application handles:

- **Validation Errors**: Invalid symbol format, missing required fields, invalid quantities
- **API Errors**: Authentication failures, insufficient balance, network issues
- **Network Failures**: Connection timeouts, DNS resolution failures

All errors are logged and displayed with clear messages.

## Assumptions

1. **Testnet Only**: This application is designed for Binance Futures Testnet only. Do not use with mainnet credentials.

2. **USDT-M Perpetual**: The bot supports USDT-margined perpetual futures contracts.

3. **Symbol Format**: Symbols should be in uppercase and end with "USDT" (e.g., BTCUSDT, ETHUSDT).

4. **Precision**: The application does not automatically adjust quantity/price precision. Users should ensure values meet Binance's precision requirements for each symbol.

5. **Environment Variables**: API credentials are expected via environment variables for security.

6. **Time Sync**: Ensure your system time is synchronized. Binance API rejects requests with significant time drift.

## Supported Trading Pairs

Any USDT-M perpetual futures pair available on Binance Futures Testnet, including:
- BTCUSDT
- ETHUSDT
- BNBUSDT
- ADAUSDT
- XRPUSDT
- And many more...

## Troubleshooting

### "API credentials not found"
Ensure environment variables are set:
```bash
echo $BINANCE_API_KEY
echo $BINANCE_API_SECRET
```

### "Timestamp for this request is outside of the recvWindow"
Sync your system time:
```bash
# macOS
sudo sntp -sS time.apple.com

# Linux
sudo ntpdate pool.ntp.org
```

### "Invalid symbol"
Check that the symbol exists on Binance Futures Testnet and is properly formatted.

## Security Notes

- Never commit API keys to version control
- Use environment variables for credentials
- This is testnet code - additional security measures needed for production
- Consider using a `.env` file with `.gitignore` for local development

## License

MIT License

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request
