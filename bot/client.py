"""
Binance Futures Testnet client wrapper.
Handles API authentication and communication with Binance Futures Testnet.
"""

import hashlib
import hmac
import os
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests
from requests.exceptions import ConnectionError, HTTPError, Timeout, RequestException

from .logging_config import get_logger


# Binance Futures Testnet endpoints
TESTNET_BASE_URL = "https://testnet.binancefuture.com"
TESTNET_FAPI_URL = f"{TESTNET_BASE_URL}/fapi/v1"


class BinanceClientError(Exception):
    """Custom exception for Binance client errors."""
    
    def __init__(self, message: str, status_code: Optional[int] = None, error_code: Optional[int] = None):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        super().__init__(self.message)


class BinanceClient:
    """
    Binance Futures Testnet API client.
    
    Handles authentication, request signing, and API communication.
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
        base_url: str = TESTNET_FAPI_URL,
        timeout: int = 30
    ):
        """
        Initialize Binance client.
        
        Args:
            api_key: Binance API key (or from BINANCE_API_KEY env var)
            api_secret: Binance API secret (or from BINANCE_API_SECRET env var)
            base_url: API base URL
            timeout: Request timeout in seconds
        """
        self.logger = get_logger()
        
        # Get credentials from env vars if not provided
        self.api_key = api_key or os.getenv("BINANCE_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET")
        
        if not self.api_key or not self.api_secret:
            raise BinanceClientError(
                "API credentials not found. Set BINANCE_API_KEY and BINANCE_API_SECRET "
                "environment variables or pass them directly."
            )
        
        self.base_url = base_url
        self.timeout = timeout
        
        # Session for connection pooling
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded"
        })
        
        self.logger.info(f"Binance client initialized. Base URL: {self.base_url}")
    
    def _generate_signature(self, params: Dict[str, Any]) -> str:
        """
        Generate HMAC SHA256 signature for request.
        
        Args:
            params: Request parameters
        
        Returns:
            Hex-encoded signature
        """
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()
        return signature
    
    def _get_timestamp(self) -> int:
        """Get current timestamp in milliseconds."""
        return int(time.time() * 1000)
    
    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = False
    ) -> Dict[str, Any]:
        """
        Make HTTP request to Binance API.
        
        Args:
            method: HTTP method (GET, POST, DELETE)
            endpoint: API endpoint
            params: Request parameters
            signed: Whether to sign the request
        
        Returns:
            JSON response as dictionary
        
        Raises:
            BinanceClientError: On API or network errors
        """
        url = f"{self.base_url}/{endpoint}"
        params = params or {}
        
        if signed:
            params["timestamp"] = self._get_timestamp()
            params["signature"] = self._generate_signature(params)
        
        self.logger.debug(f"API Request: {method} {url}")
        self.logger.debug(f"Parameters: {self._mask_sensitive_params(params)}")
        
        try:
            if method == "GET":
                response = self.session.get(url, params=params, timeout=self.timeout)
            elif method == "POST":
                response = self.session.post(url, data=params, timeout=self.timeout)
            elif method == "DELETE":
                response = self.session.delete(url, params=params, timeout=self.timeout)
            else:
                raise BinanceClientError(f"Unsupported HTTP method: {method}")
            
            self.logger.debug(f"API Response Status: {response.status_code}")
            self.logger.debug(f"API Response: {response.text}")
            
            # Handle API errors
            if response.status_code != 200:
                error_data = response.json() if response.text else {}
                error_msg = error_data.get("msg", "Unknown error")
                error_code = error_data.get("code", 0)
                
                self.logger.error(
                    f"API Error: {error_msg} (code: {error_code}, status: {response.status_code})"
                )
                raise BinanceClientError(
                    message=f"Binance API Error: {error_msg}",
                    status_code=response.status_code,
                    error_code=error_code
                )
            
            return response.json()
            
        except ConnectionError as e:
            self.logger.error(f"Connection error: {e}")
            raise BinanceClientError(f"Connection failed: {e}")
        except Timeout as e:
            self.logger.error(f"Request timeout: {e}")
            raise BinanceClientError(f"Request timed out: {e}")
        except HTTPError as e:
            self.logger.error(f"HTTP error: {e}")
            raise BinanceClientError(f"HTTP error: {e}")
        except RequestException as e:
            self.logger.error(f"Request exception: {e}")
            raise BinanceClientError(f"Request failed: {e}")
    
    def _mask_sensitive_params(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Mask sensitive parameters for logging."""
        masked = params.copy()
        if "signature" in masked:
            masked["signature"] = "***"
        return masked
    
    def get_server_time(self) -> Dict[str, Any]:
        """
        Get Binance server time.
        
        Returns:
            Server time response
        """
        return self._request("GET", "time")
    
    def get_exchange_info(self) -> Dict[str, Any]:
        """
        Get exchange trading rules and symbol information.
        
        Returns:
            Exchange information
        """
        return self._request("GET", "exchangeInfo")
    
    def get_account_info(self) -> Dict[str, Any]:
        """
        Get current account information.
        
        Returns:
            Account information
        """
        return self._request("GET", "account", signed=True)
    
    def get_balance(self) -> Dict[str, Any]:
        """
        Get account balance.
        
        Returns:
            Balance information
        """
        return self._request("GET", "balance", signed=True)
    
    def get_position_info(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        """
        Get position information.
        
        Args:
            symbol: Trading pair symbol (optional)
        
        Returns:
            Position information
        """
        params = {}
        if symbol:
            params["symbol"] = symbol
        return self._request("GET", "positionRisk", params=params, signed=True)
    
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: Optional[str] = None,
        stop_price: Optional[str] = None,
        time_in_force: Optional[str] = None,
        reduce_only: bool = False,
        close_position: bool = False
    ) -> Dict[str, Any]:
        """
        Place a new order.
        
        Args:
            symbol: Trading pair symbol
            side: Order side (BUY/SELL)
            order_type: Order type (MARKET, LIMIT, etc.)
            quantity: Order quantity
            price: Order price (for LIMIT orders)
            stop_price: Stop price (for STOP orders)
            time_in_force: Time in force (GTC, IOC, FOK)
            reduce_only: Reduce only flag
            close_position: Close position flag
        
        Returns:
            Order response
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity
        }
        
        if price:
            params["price"] = price
        
        if stop_price:
            params["stopPrice"] = stop_price
        
        if time_in_force:
            params["timeInForce"] = time_in_force
        elif order_type == "LIMIT":
            params["timeInForce"] = "GTC"  # Good Till Cancel
        
        if reduce_only:
            params["reduceOnly"] = "true"
        
        if close_position:
            params["closePosition"] = "true"
        
        self.logger.info(f"Placing {order_type} {side} order for {symbol}")
        return self._request("POST", "order", params=params, signed=True)
    
    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Cancel an existing order.
        
        Args:
            symbol: Trading pair symbol
            order_id: Order ID to cancel
        
        Returns:
            Cancellation response
        """
        params = {
            "symbol": symbol,
            "orderId": order_id
        }
        return self._request("DELETE", "order", params=params, signed=True)
    
    def get_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Get order details.
        
        Args:
            symbol: Trading pair symbol
            order_id: Order ID
        
        Returns:
            Order details
        """
        params = {
            "symbol": symbol,
            "orderId": order_id
        }
        return self._request("GET", "order", params=params, signed=True)
    
    def get_open_orders(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        """
        Get all open orders.
        
        Args:
            symbol: Trading pair symbol (optional)
        
        Returns:
            List of open orders
        """
        params = {}
        if symbol:
            params["symbol"] = symbol
        return self._request("GET", "openOrders", params=params, signed=True)
    
    def test_connectivity(self) -> bool:
        """
        Test API connectivity.
        
        Returns:
            True if connection successful
        """
        try:
            self._request("GET", "ping")
            self.logger.info("API connectivity test passed")
            return True
        except BinanceClientError:
            self.logger.error("API connectivity test failed")
            return False
