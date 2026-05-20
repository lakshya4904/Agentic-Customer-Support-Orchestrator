"""
Database Tool Functions for Enterprise Support Agent

This module provides tool functions that query the SQLite database for order information.
These functions are designed to be registered with the PydanticAI agent and provide
formatted order details with proper currency and date formatting.

Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5
"""

import logging
from typing import Optional
from datetime import datetime
from data.database.db_manager import DatabaseManager

# Configure logging
logger = logging.getLogger(__name__)


def tool_get_order_details(db_manager: DatabaseManager, order_id: str) -> str:
    """
    Retrieve and format complete order details from the database.
    
    This function queries the SQLite database for order information and formats
    it for display to the customer support agent. It handles missing orders
    gracefully and ensures consistent formatting of currency and dates.
    
    Args:
        db_manager: DatabaseManager instance for database access
        order_id: The unique order identifier to query
        
    Returns:
        Formatted string containing order details with labeled fields, or
        "Order ID not verified" if the order does not exist
        
    Formatting Rules:
        - Currency values: Dollar sign prefix with exactly two decimal places ($X.XX)
        - Dates: YYYY-MM-DD HH:MM format
        - Fields: Labeled on separate lines for readability
        
    Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5, 15.1, 15.2, 15.3
    
    Examples:
        >>> db_manager = DatabaseManager("data/database/database.db")
        >>> tool_get_order_details(db_manager, "ORD-001")
        'Order ID: ORD-001\\nCustomer ID: CUST-101\\nProduct: Laptop Pro 15\\n...'
        
        >>> tool_get_order_details(db_manager, "ORD-999")
        'Order ID not verified'
    """
    try:
        # Query the database for order details
        order = db_manager.get_order_by_id(order_id)
        
        # Handle missing orders
        if order is None:
            logger.info(f"Order not found in database: {order_id}")
            return "Order ID not verified"
        
        # Format currency with two decimal places
        formatted_amount = f"${order['total_amount']:.2f}"
        
        # Format date in YYYY-MM-DD HH:MM format
        # The order_date is stored as a string in the database
        formatted_date = _format_order_date(order['order_date'])
        
        # Format order details with labeled fields on separate lines
        formatted_details = (
            f"Order ID: {order['order_id']}\n"
            f"Customer ID: {order['customer_id']}\n"
            f"Product: {order['product_name']}\n"
            f"Quantity: {order['quantity']}\n"
            f"Status: {order['status']}\n"
            f"Order Date: {formatted_date}\n"
            f"Total Amount: {formatted_amount}"
        )
        
        logger.info(f"Successfully formatted order details for: {order_id}")
        return formatted_details
        
    except Exception as e:
        # Graceful error handling - don't expose internal errors to users
        logger.error(f"Error retrieving order details for {order_id}: {e}")
        return "Order details not found"


def _format_order_date(date_str: str) -> str:
    """
    Format order date string to YYYY-MM-DD HH:MM format.
    
    This helper function handles various date string formats and converts them
    to the standardized YYYY-MM-DD HH:MM format required by the specification.
    
    Args:
        date_str: Date string from the database
        
    Returns:
        Formatted date string in YYYY-MM-DD HH:MM format
        
    Validates: Requirements 2.5, 15.3
    """
    try:
        # Try parsing common datetime formats
        # Format 1: YYYY-MM-DD HH:MM:SS (SQLite default)
        if len(date_str) > 16:
            dt = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
        # Format 2: YYYY-MM-DD HH:MM (already in target format)
        else:
            dt = datetime.strptime(date_str, "%Y-%m-%d %H:%M")
        
        # Return in YYYY-MM-DD HH:MM format
        return dt.strftime("%Y-%m-%d %H:%M")
        
    except ValueError:
        # If parsing fails, try to return the original string
        # This handles edge cases where the date is already in the correct format
        logger.warning(f"Could not parse date string: {date_str}, returning as-is")
        return date_str


def format_currency(amount: float) -> str:
    """
    Format a currency amount with dollar sign and two decimal places.
    
    This utility function ensures consistent currency formatting across the system.
    
    Args:
        amount: The numeric amount to format
        
    Returns:
        Formatted currency string (e.g., "$1299.99", "$49.00")
        
    Validates: Requirements 2.4, 15.2
    
    Examples:
        >>> format_currency(1299.99)
        '$1299.99'
        
        >>> format_currency(49.0)
        '$49.00'
        
        >>> format_currency(1000)
        '$1000.00'
    """
    return f"${amount:.2f}"


def format_date(date_str: str) -> str:
    """
    Format a date string to YYYY-MM-DD HH:MM format.
    
    This is a public wrapper around _format_order_date for use in other modules.
    
    Args:
        date_str: Date string to format
        
    Returns:
        Formatted date string in YYYY-MM-DD HH:MM format
        
    Validates: Requirements 2.5, 15.3
    """
    return _format_order_date(date_str)
