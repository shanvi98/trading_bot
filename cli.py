#!/usr/bin/env python3
"""
Binance Futures Testnet Trading Bot - CLI Entry Point

A command-line interface for placing orders on Binance Futures Testnet.
Supports MARKET, LIMIT, STOP_MARKET, and STOP orders.

Usage:
    python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
    python cli.py order --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 50000
    python cli.py balance
    python cli.py test
"""

import argparse
import sys
from typing import Optional

from bot.client import BinanceClient, BinanceClientError
from bot.logging_config import setup_logging, get_logger
from bot.orders import OrderManager, OrderError
from bot.validators import ValidationError


def print_banner():
    """Print application banner."""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║       Binance Futures Testnet Trading Bot v1.0.0             ║
║                   USDT-M Perpetual                           ║
╚══════════════════════════════════════════════════════════════╝
"""
    print(banner)


def print_success(message: str):
    """Print success message."""
    print(f"\n✅ SUCCESS: {message}")


def print_error(message: str):
    """Print error message."""
    print(f"\n❌ ERROR: {message}")


def print_warning(message: str):
    """Print warning message."""
    print(f"\n⚠️  WARNING: {message}")


def print_info(message: str):
    """Print info message."""
    print(f"\nℹ️  INFO: {message}")


def print_order_summary(order_data: dict, title: str = "ORDER DETAILS"):
    """Print formatted order summary."""
    print(f"\n{'─' * 50}")
    print(f"  {title}")
    print(f"{'─' * 50}")
    for key, value in order_data.items():
        print(f"  {key.replace('_', ' ').title():20}: {value}")
    print(f"{'─' * 50}")


def create_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet Trading Bot - Place orders on USDT-M Futures",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Place a market buy order
  python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Place a limit sell order
  python cli.py order --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3000

  # Place a stop market order (bonus feature)
  python cli.py order --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 40000

  # Check account balance
  python cli.py balance

  # Test API connectivity
  python cli.py test

Environment Variables:
  BINANCE_API_KEY      Your Binance Futures Testnet API key
  BINANCE_API_SECRET   Your Binance Futures Testnet API secret
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Order command
    order_parser = subparsers.add_parser(
        "order",
        help="Place a new order",
        description="Place a new order on Binance Futures Testnet"
    )
    order_parser.add_argument(
        "--symbol", "-s",
        required=True,
        help="Trading pair symbol (e.g., BTCUSDT, ETHUSDT)"
    )
    order_parser.add_argument(
        "--side", "-S",
        required=True,
        choices=["BUY", "SELL", "buy", "sell"],
        help="Order side: BUY or SELL"
    )
    order_parser.add_argument(
        "--type", "-t",
        required=True,
        choices=["MARKET", "LIMIT", "STOP", "STOP_MARKET", "market", "limit", "stop", "stop_market"],
        help="Order type: MARKET, LIMIT, STOP, or STOP_MARKET"
    )
    order_parser.add_argument(
        "--quantity", "-q",
        required=True,
        help="Order quantity"
    )
    order_parser.add_argument(
        "--price", "-p",
        help="Order price (required for LIMIT and STOP orders)"
    )
    order_parser.add_argument(
        "--stop-price", "-sp",
        help="Stop price (required for STOP and STOP_MARKET orders)"
    )
    
    # Balance command
    subparsers.add_parser(
        "balance",
        help="Show account balance",
        description="Display current account balance"
    )
    
    # Positions command
    subparsers.add_parser(
        "positions",
        help="Show open positions",
        description="Display current open positions"
    )
    
    # Test command
    subparsers.add_parser(
        "test",
        help="Test API connectivity",
        description="Test connection to Binance Futures Testnet API"
    )
    
    # Cancel command
    cancel_parser = subparsers.add_parser(
        "cancel",
        help="Cancel an order",
        description="Cancel an existing order"
    )
    cancel_parser.add_argument(
        "--symbol", "-s",
        required=True,
        help="Trading pair symbol"
    )
    cancel_parser.add_argument(
        "--order-id", "-o",
        required=True,
        type=int,
        help="Order ID to cancel"
    )
    
    # Open orders command
    open_orders_parser = subparsers.add_parser(
        "orders",
        help="Show open orders",
        description="Display current open orders"
    )
    open_orders_parser.add_argument(
        "--symbol", "-s",
        help="Filter by trading pair symbol (optional)"
    )
    
    return parser


def cmd_order(args, client: BinanceClient) -> int:
    """Handle order command."""
    logger = get_logger()
    order_manager = OrderManager(client)
    
    try:
        # Print order request summary
        print_info("Processing order request...")
        request_data = {
            "symbol": args.symbol.upper(),
            "side": args.side.upper(),
            "type": args.type.upper(),
            "quantity": args.quantity
        }
        if args.price:
            request_data["price"] = args.price
        if args.stop_price:
            request_data["stop_price"] = args.stop_price
        
        print_order_summary(request_data, "ORDER REQUEST")
        
        # Create and place order
        order_request = order_manager.create_order_request(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price
        )
        
        response = order_manager.place_order(order_request)
        
        # Print response
        print_order_summary(response.to_dict(), "ORDER RESPONSE")
        
        if response.status in ["NEW", "FILLED", "PARTIALLY_FILLED"]:
            print_success(f"Order placed successfully! Order ID: {response.order_id}")
            return 0
        else:
            print_warning(f"Order status: {response.status}")
            return 0
            
    except ValidationError as e:
        print_error(f"Validation failed: {e}")
        logger.error(f"Validation error: {e}")
        return 1
    except OrderError as e:
        print_error(f"Order failed: {e}")
        logger.error(f"Order error: {e}")
        return 1
    except BinanceClientError as e:
        print_error(f"API error: {e}")
        logger.error(f"API error: {e}")
        return 1


def cmd_balance(client: BinanceClient) -> int:
    """Handle balance command."""
    logger = get_logger()
    
    try:
        print_info("Fetching account balance...")
        balances = client.get_balance()
        
        print(f"\n{'─' * 60}")
        print(f"  {'ACCOUNT BALANCE':^56}")
        print(f"{'─' * 60}")
        print(f"  {'Asset':<10} {'Balance':>15} {'Available':>15} {'In Orders':>15}")
        print(f"{'─' * 60}")
        
        for balance in balances:
            asset = balance.get("asset", "")
            total = float(balance.get("balance", 0))
            available = float(balance.get("availableBalance", 0))
            in_orders = total - available
            
            # Only show non-zero balances
            if total > 0:
                print(f"  {asset:<10} {total:>15.4f} {available:>15.4f} {in_orders:>15.4f}")
        
        print(f"{'─' * 60}")
        print_success("Balance retrieved successfully")
        return 0
        
    except BinanceClientError as e:
        print_error(f"Failed to get balance: {e}")
        logger.error(f"Balance error: {e}")
        return 1


def cmd_positions(client: BinanceClient) -> int:
    """Handle positions command."""
    logger = get_logger()
    
    try:
        print_info("Fetching open positions...")
        positions = client.get_position_info()
        
        # Filter positions with non-zero amount
        active_positions = [
            p for p in positions 
            if float(p.get("positionAmt", 0)) != 0
        ]
        
        if not active_positions:
            print_info("No open positions")
            return 0
        
        print(f"\n{'─' * 80}")
        print(f"  {'OPEN POSITIONS':^76}")
        print(f"{'─' * 80}")
        print(f"  {'Symbol':<12} {'Side':<6} {'Amount':>12} {'Entry Price':>14} {'Mark Price':>14} {'PnL':>14}")
        print(f"{'─' * 80}")
        
        for pos in active_positions:
            symbol = pos.get("symbol", "")
            amount = float(pos.get("positionAmt", 0))
            side = "LONG" if amount > 0 else "SHORT"
            entry_price = float(pos.get("entryPrice", 0))
            mark_price = float(pos.get("markPrice", 0))
            unrealized_pnl = float(pos.get("unRealizedProfit", 0))
            
            print(f"  {symbol:<12} {side:<6} {abs(amount):>12.4f} {entry_price:>14.2f} {mark_price:>14.2f} {unrealized_pnl:>14.4f}")
        
        print(f"{'─' * 80}")
        print_success("Positions retrieved successfully")
        return 0
        
    except BinanceClientError as e:
        print_error(f"Failed to get positions: {e}")
        logger.error(f"Positions error: {e}")
        return 1


def cmd_test(client: BinanceClient) -> int:
    """Handle test command."""
    logger = get_logger()
    
    print_info("Testing API connectivity...")
    
    try:
        # Test ping
        if not client.test_connectivity():
            print_error("API ping failed")
            return 1
        
        # Test server time
        server_time = client.get_server_time()
        print_info(f"Server time: {server_time.get('serverTime')}")
        
        # Test authentication
        print_info("Testing authentication...")
        account = client.get_account_info()
        print_info(f"Account can trade: {account.get('canTrade')}")
        
        print_success("All connectivity tests passed!")
        return 0
        
    except BinanceClientError as e:
        print_error(f"Connectivity test failed: {e}")
        logger.error(f"Test error: {e}")
        return 1


def cmd_cancel(args, client: BinanceClient) -> int:
    """Handle cancel command."""
    logger = get_logger()
    order_manager = OrderManager(client)
    
    try:
        print_info(f"Cancelling order {args.order_id} for {args.symbol}...")
        
        response = order_manager.cancel_order(args.symbol.upper(), args.order_id)
        
        print_order_summary({
            "order_id": response.get("orderId"),
            "symbol": response.get("symbol"),
            "status": response.get("status")
        }, "CANCEL RESPONSE")
        
        print_success(f"Order {args.order_id} cancelled successfully!")
        return 0
        
    except OrderError as e:
        print_error(f"Cancel failed: {e}")
        logger.error(f"Cancel error: {e}")
        return 1


def cmd_open_orders(args, client: BinanceClient) -> int:
    """Handle open orders command."""
    logger = get_logger()
    
    try:
        symbol = args.symbol.upper() if args.symbol else None
        print_info(f"Fetching open orders{f' for {symbol}' if symbol else ''}...")
        
        orders = client.get_open_orders(symbol)
        
        if not orders:
            print_info("No open orders")
            return 0
        
        print(f"\n{'─' * 100}")
        print(f"  {'OPEN ORDERS':^96}")
        print(f"{'─' * 100}")
        print(f"  {'Order ID':<12} {'Symbol':<10} {'Side':<6} {'Type':<12} {'Qty':>10} {'Price':>12} {'Status':<12}")
        print(f"{'─' * 100}")
        
        for order in orders:
            print(f"  {order.get('orderId', ''):<12} "
                  f"{order.get('symbol', ''):<10} "
                  f"{order.get('side', ''):<6} "
                  f"{order.get('type', ''):<12} "
                  f"{order.get('origQty', ''):>10} "
                  f"{order.get('price', ''):>12} "
                  f"{order.get('status', ''):<12}")
        
        print(f"{'─' * 100}")
        print_success(f"Found {len(orders)} open order(s)")
        return 0
        
    except BinanceClientError as e:
        print_error(f"Failed to get orders: {e}")
        logger.error(f"Orders error: {e}")
        return 1


def main() -> int:
    """Main entry point."""
    # Setup logging
    setup_logging()
    logger = get_logger()
    
    # Print banner
    print_banner()
    
    # Parse arguments
    parser = create_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 0
    
    logger.info(f"Command: {args.command}")
    logger.info(f"Arguments: {args}")
    
    # Initialize client
    try:
        client = BinanceClient()
    except BinanceClientError as e:
        print_error(f"Failed to initialize client: {e}")
        print_info("Make sure BINANCE_API_KEY and BINANCE_API_SECRET environment variables are set.")
        return 1
    
    # Route to command handler
    if args.command == "order":
        return cmd_order(args, client)
    elif args.command == "balance":
        return cmd_balance(client)
    elif args.command == "positions":
        return cmd_positions(client)
    elif args.command == "test":
        return cmd_test(client)
    elif args.command == "cancel":
        return cmd_cancel(args, client)
    elif args.command == "orders":
        return cmd_open_orders(args, client)
    else:
        parser.print_help()
        return 0


if __name__ == "__main__":
    sys.exit(main())
