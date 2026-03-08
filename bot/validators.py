"""
Input validation module for trading bot.
Validates user input for order parameters.
"""

import re
from decimal import Decimal, InvalidOperation
from typing import Optional, Tuple

from .logging_config import get_logger


# Valid order types
VALID_ORDER_TYPES = ["MARKET", "LIMIT", "STOP", "STOP_MARKET", "TAKE_PROFIT", "TAKE_PROFIT_MARKET"]
VALID_SIDES = ["BUY", "SELL"]

# Common trading pair patterns
SYMBOL_PATTERN = re.compile(r"^[A-Z]{2,10}USDT$", re.IGNORECASE)


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


def validate_symbol(symbol: str) -> str:
    """
    Validate trading symbol format.
    
    Args:
        symbol: Trading pair symbol (e.g., BTCUSDT)
    
    Returns:
        Uppercased valid symbol
    
    Raises:
        ValidationError: If symbol format is invalid
    """
    logger = get_logger()
    
    if not symbol:
        raise ValidationError("Symbol cannot be empty")
    
    symbol = symbol.upper().strip()
    
    if not SYMBOL_PATTERN.match(symbol):
        raise ValidationError(
            f"Invalid symbol format: {symbol}. "
            "Expected format: XXXUSDT (e.g., BTCUSDT, ETHUSDT)"
        )
    
    logger.debug(f"Symbol validated: {symbol}")
    return symbol


def validate_side(side: str) -> str:
    """
    Validate order side.
    
    Args:
        side: Order side (BUY or SELL)
    
    Returns:
        Uppercased valid side
    
    Raises:
        ValidationError: If side is invalid
    """
    logger = get_logger()
    
    if not side:
        raise ValidationError("Side cannot be empty")
    
    side = side.upper().strip()
    
    if side not in VALID_SIDES:
        raise ValidationError(
            f"Invalid side: {side}. Must be one of: {', '.join(VALID_SIDES)}"
        )
    
    logger.debug(f"Side validated: {side}")
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validate order type.
    
    Args:
        order_type: Type of order (MARKET, LIMIT, etc.)
    
    Returns:
        Uppercased valid order type
    
    Raises:
        ValidationError: If order type is invalid
    """
    logger = get_logger()
    
    if not order_type:
        raise ValidationError("Order type cannot be empty")
    
    order_type = order_type.upper().strip()
    
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type: {order_type}. "
            f"Must be one of: {', '.join(VALID_ORDER_TYPES)}"
        )
    
    logger.debug(f"Order type validated: {order_type}")
    return order_type


def validate_quantity(quantity: str) -> Decimal:
    """
    Validate order quantity.
    
    Args:
        quantity: Order quantity as string
    
    Returns:
        Validated quantity as Decimal
    
    Raises:
        ValidationError: If quantity is invalid
    """
    logger = get_logger()
    
    if not quantity:
        raise ValidationError("Quantity cannot be empty")
    
    try:
        qty = Decimal(str(quantity).strip())
    except InvalidOperation:
        raise ValidationError(f"Invalid quantity format: {quantity}")
    
    if qty <= 0:
        raise ValidationError(f"Quantity must be positive: {qty}")
    
    logger.debug(f"Quantity validated: {qty}")
    return qty


def validate_price(price: Optional[str], order_type: str) -> Optional[Decimal]:
    """
    Validate order price.
    
    Args:
        price: Order price as string (optional)
        order_type: Order type to determine if price is required
    
    Returns:
        Validated price as Decimal or None
    
    Raises:
        ValidationError: If price is invalid or required but missing
    """
    logger = get_logger()
    
    # Price is required for LIMIT orders
    requires_price = order_type in ["LIMIT", "STOP", "TAKE_PROFIT"]
    
    if requires_price and not price:
        raise ValidationError(f"Price is required for {order_type} orders")
    
    if not price:
        logger.debug("No price provided (not required)")
        return None
    
    try:
        prc = Decimal(str(price).strip())
    except InvalidOperation:
        raise ValidationError(f"Invalid price format: {price}")
    
    if prc <= 0:
        raise ValidationError(f"Price must be positive: {prc}")
    
    logger.debug(f"Price validated: {prc}")
    return prc


def validate_stop_price(stop_price: Optional[str], order_type: str) -> Optional[Decimal]:
    """
    Validate stop price for stop orders.
    
    Args:
        stop_price: Stop price as string (optional)
        order_type: Order type to determine if stop price is required
    
    Returns:
        Validated stop price as Decimal or None
    
    Raises:
        ValidationError: If stop price is invalid or required but missing
    """
    logger = get_logger()
    
    # Stop price is required for STOP orders
    requires_stop_price = order_type in ["STOP", "STOP_MARKET", "TAKE_PROFIT", "TAKE_PROFIT_MARKET"]
    
    if requires_stop_price and not stop_price:
        raise ValidationError(f"Stop price is required for {order_type} orders")
    
    if not stop_price:
        logger.debug("No stop price provided (not required)")
        return None
    
    try:
        sp = Decimal(str(stop_price).strip())
    except InvalidOperation:
        raise ValidationError(f"Invalid stop price format: {stop_price}")
    
    if sp <= 0:
        raise ValidationError(f"Stop price must be positive: {sp}")
    
    logger.debug(f"Stop price validated: {sp}")
    return sp


def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
    stop_price: Optional[str] = None
) -> Tuple[str, str, str, Decimal, Optional[Decimal], Optional[Decimal]]:
    """
    Validate all order parameters at once.
    
    Args:
        symbol: Trading pair symbol
        side: Order side
        order_type: Order type
        quantity: Order quantity
        price: Order price (optional)
        stop_price: Stop price (optional)
    
    Returns:
        Tuple of validated parameters
    
    Raises:
        ValidationError: If any parameter is invalid
    """
    logger = get_logger()
    logger.info("Validating order parameters...")
    
    validated_symbol = validate_symbol(symbol)
    validated_side = validate_side(side)
    validated_order_type = validate_order_type(order_type)
    validated_quantity = validate_quantity(quantity)
    validated_price = validate_price(price, validated_order_type)
    validated_stop_price = validate_stop_price(stop_price, validated_order_type)
    
    logger.info("All order parameters validated successfully")
    
    return (
        validated_symbol,
        validated_side,
        validated_order_type,
        validated_quantity,
        validated_price,
        validated_stop_price
    )
