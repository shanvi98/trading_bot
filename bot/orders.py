"""
Order placement and management logic.
Provides high-level order operations using the Binance client.
"""

from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Dict, Optional

from .client import BinanceClient, BinanceClientError
from .logging_config import get_logger
from .validators import validate_order_params, ValidationError


@dataclass
class OrderRequest:
    """Represents an order request."""
    symbol: str
    side: str
    order_type: str
    quantity: Decimal
    price: Optional[Decimal] = None
    stop_price: Optional[Decimal] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for display."""
        data = {
            "symbol": self.symbol,
            "side": self.side,
            "type": self.order_type,
            "quantity": str(self.quantity)
        }
        if self.price:
            data["price"] = str(self.price)
        if self.stop_price:
            data["stop_price"] = str(self.stop_price)
        return data


@dataclass
class OrderResponse:
    """Represents an order response."""
    order_id: int
    symbol: str
    side: str
    order_type: str
    status: str
    quantity: str
    executed_qty: str
    price: str
    avg_price: Optional[str] = None
    stop_price: Optional[str] = None
    time_in_force: Optional[str] = None
    update_time: Optional[int] = None
    raw_response: Optional[Dict[str, Any]] = None
    
    @classmethod
    def from_api_response(cls, response: Dict[str, Any]) -> "OrderResponse":
        """Create OrderResponse from API response."""
        return cls(
            order_id=response.get("orderId"),
            symbol=response.get("symbol"),
            side=response.get("side"),
            order_type=response.get("type"),
            status=response.get("status"),
            quantity=response.get("origQty", "0"),
            executed_qty=response.get("executedQty", "0"),
            price=response.get("price", "0"),
            avg_price=response.get("avgPrice"),
            stop_price=response.get("stopPrice"),
            time_in_force=response.get("timeInForce"),
            update_time=response.get("updateTime"),
            raw_response=response
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for display."""
        data = {
            "order_id": self.order_id,
            "symbol": self.symbol,
            "side": self.side,
            "type": self.order_type,
            "status": self.status,
            "quantity": self.quantity,
            "executed_qty": self.executed_qty,
            "price": self.price
        }
        if self.avg_price:
            data["avg_price"] = self.avg_price
        if self.stop_price:
            data["stop_price"] = self.stop_price
        return data


class OrderError(Exception):
    """Custom exception for order-related errors."""
    pass


class OrderManager:
    """
    Manages order placement and operations.
    
    Provides validated order placement with proper error handling.
    """
    
    def __init__(self, client: BinanceClient):
        """
        Initialize OrderManager.
        
        Args:
            client: BinanceClient instance
        """
        self.client = client
        self.logger = get_logger()
    
    def create_order_request(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: Optional[str] = None,
        stop_price: Optional[str] = None
    ) -> OrderRequest:
        """
        Create and validate an order request.
        
        Args:
            symbol: Trading pair symbol
            side: Order side
            order_type: Order type
            quantity: Order quantity
            price: Order price
            stop_price: Stop price
        
        Returns:
            Validated OrderRequest
        
        Raises:
            OrderError: If validation fails
        """
        try:
            validated = validate_order_params(
                symbol=symbol,
                side=side,
                order_type=order_type,
                quantity=quantity,
                price=price,
                stop_price=stop_price
            )
            
            return OrderRequest(
                symbol=validated[0],
                side=validated[1],
                order_type=validated[2],
                quantity=validated[3],
                price=validated[4],
                stop_price=validated[5]
            )
        except ValidationError as e:
            raise OrderError(f"Validation error: {e}")
    
    def place_order(self, request: OrderRequest) -> OrderResponse:
        """
        Place an order using the provided request.
        
        Args:
            request: OrderRequest instance
        
        Returns:
            OrderResponse with order details
        
        Raises:
            OrderError: If order placement fails
        """
        self.logger.info("=" * 60)
        self.logger.info("ORDER REQUEST SUMMARY")
        self.logger.info("=" * 60)
        for key, value in request.to_dict().items():
            self.logger.info(f"  {key}: {value}")
        self.logger.info("=" * 60)
        
        try:
            response = self.client.place_order(
                symbol=request.symbol,
                side=request.side,
                order_type=request.order_type,
                quantity=str(request.quantity),
                price=str(request.price) if request.price else None,
                stop_price=str(request.stop_price) if request.stop_price else None
            )
            
            order_response = OrderResponse.from_api_response(response)
            
            self.logger.info("=" * 60)
            self.logger.info("ORDER RESPONSE DETAILS")
            self.logger.info("=" * 60)
            for key, value in order_response.to_dict().items():
                self.logger.info(f"  {key}: {value}")
            self.logger.info("=" * 60)
            
            return order_response
            
        except BinanceClientError as e:
            self.logger.error(f"Order placement failed: {e}")
            raise OrderError(f"Order placement failed: {e}")
    
    def place_market_order(
        self,
        symbol: str,
        side: str,
        quantity: str
    ) -> OrderResponse:
        """
        Place a market order.
        
        Args:
            symbol: Trading pair symbol
            side: Order side (BUY/SELL)
            quantity: Order quantity
        
        Returns:
            OrderResponse with order details
        """
        self.logger.info(f"Placing MARKET {side} order for {quantity} {symbol}")
        
        request = self.create_order_request(
            symbol=symbol,
            side=side,
            order_type="MARKET",
            quantity=quantity
        )
        
        return self.place_order(request)
    
    def place_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: str,
        price: str
    ) -> OrderResponse:
        """
        Place a limit order.
        
        Args:
            symbol: Trading pair symbol
            side: Order side (BUY/SELL)
            quantity: Order quantity
            price: Limit price
        
        Returns:
            OrderResponse with order details
        """
        self.logger.info(f"Placing LIMIT {side} order for {quantity} {symbol} at {price}")
        
        request = self.create_order_request(
            symbol=symbol,
            side=side,
            order_type="LIMIT",
            quantity=quantity,
            price=price
        )
        
        return self.place_order(request)
    
    def place_stop_market_order(
        self,
        symbol: str,
        side: str,
        quantity: str,
        stop_price: str
    ) -> OrderResponse:
        """
        Place a stop market order (bonus feature).
        
        Args:
            symbol: Trading pair symbol
            side: Order side (BUY/SELL)
            quantity: Order quantity
            stop_price: Stop trigger price
        
        Returns:
            OrderResponse with order details
        """
        self.logger.info(f"Placing STOP_MARKET {side} order for {quantity} {symbol} at stop {stop_price}")
        
        request = self.create_order_request(
            symbol=symbol,
            side=side,
            order_type="STOP_MARKET",
            quantity=quantity,
            stop_price=stop_price
        )
        
        return self.place_order(request)
    
    def place_stop_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: str,
        price: str,
        stop_price: str
    ) -> OrderResponse:
        """
        Place a stop limit order (bonus feature).
        
        Args:
            symbol: Trading pair symbol
            side: Order side (BUY/SELL)
            quantity: Order quantity
            price: Limit price
            stop_price: Stop trigger price
        
        Returns:
            OrderResponse with order details
        """
        self.logger.info(
            f"Placing STOP LIMIT {side} order for {quantity} {symbol} "
            f"at {price} with stop {stop_price}"
        )
        
        request = self.create_order_request(
            symbol=symbol,
            side=side,
            order_type="STOP",
            quantity=quantity,
            price=price,
            stop_price=stop_price
        )
        
        return self.place_order(request)
    
    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Cancel an order.
        
        Args:
            symbol: Trading pair symbol
            order_id: Order ID to cancel
        
        Returns:
            Cancellation response
        """
        self.logger.info(f"Cancelling order {order_id} for {symbol}")
        
        try:
            response = self.client.cancel_order(symbol, order_id)
            self.logger.info(f"Order {order_id} cancelled successfully")
            return response
        except BinanceClientError as e:
            self.logger.error(f"Order cancellation failed: {e}")
            raise OrderError(f"Order cancellation failed: {e}")
    
    def get_order_status(self, symbol: str, order_id: int) -> OrderResponse:
        """
        Get order status.
        
        Args:
            symbol: Trading pair symbol
            order_id: Order ID
        
        Returns:
            OrderResponse with current order details
        """
        self.logger.info(f"Getting status for order {order_id} on {symbol}")
        
        try:
            response = self.client.get_order(symbol, order_id)
            return OrderResponse.from_api_response(response)
        except BinanceClientError as e:
            self.logger.error(f"Failed to get order status: {e}")
            raise OrderError(f"Failed to get order status: {e}")
