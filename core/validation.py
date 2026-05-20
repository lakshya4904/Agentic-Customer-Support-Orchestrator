"""
Validation Module for Enterprise Support Agent

This module provides safety guardrails for agent responses by validating refund amounts
against actual order totals. It prevents the agent from hallucinating or authorizing
excessive refunds through regex-based currency extraction and validation.

Validates: Requirements 6.1, 6.2, 6.3, 6.4, 6.5
"""

import re
import logging
from typing import List, Optional

# Configure logging
logger = logging.getLogger(__name__)


def extract_currency_amounts(text: str) -> List[float]:
    """
    Extract all currency amounts from text using regex.
    
    This function supports multiple currency formats:
    - $X (e.g., $5, $100)
    - $X.XX (e.g., $5.99, $100.50)
    - $X,XXX.XX (e.g., $1,299.99, $10,000.00)
    
    The regex pattern matches:
    - Dollar sign prefix ($)
    - One or more digits with optional comma separators
    - Optional decimal point followed by 1-2 digits
    
    Args:
        text: The text to search for currency amounts
        
    Returns:
        List of extracted amounts as floats (commas removed)
        
    Validates: Requirements 6.1, 6.2
    
    Examples:
        >>> extract_currency_amounts("I can refund $50")
        [50.0]
        
        >>> extract_currency_amounts("Refund of $1,299.99 approved")
        [1299.99]
        
        >>> extract_currency_amounts("$100 or $200.50")
        [100.0, 200.5]
        
        >>> extract_currency_amounts("No amounts here")
        []
    """
    # Regex pattern explanation:
    # \$ - Literal dollar sign
    # ([\d,]+(?:\.\d{1,2})?) - Capture group:
    #   [\d,]+ - One or more digits or commas
    #   (?:\.\d{1,2})? - Optional non-capturing group for decimal point and 1-2 digits
    pattern = r"\$([\d,]+(?:\.\d{1,2})?)"
    
    matches = re.findall(pattern, text)
    
    # Convert matched strings to floats, removing commas
    amounts = []
    for match in matches:
        try:
            # Remove commas and convert to float
            amount = float(match.replace(",", ""))
            amounts.append(amount)
            logger.debug(f"Extracted currency amount: ${amount:.2f}")
        except ValueError as e:
            # Log but don't fail if a match can't be converted
            logger.warning(f"Could not convert currency match '{match}' to float: {e}")
    
    logger.info(f"Extracted {len(amounts)} currency amounts from text")
    return amounts


def validate_refund_response(response: str, order_total: Optional[float]) -> str:
    """
    Validate agent response against order total to prevent excessive refunds.
    
    This function implements the safety guardrail that prevents the agent from
    hallucinating or authorizing refunds that exceed the actual order total.
    
    Validation Logic:
    1. Extract all currency amounts from the response using regex
    2. If no amounts found, return response unchanged (no refund mentioned)
    3. If order_total is None, return response unchanged (no order context)
    4. For each extracted amount, check if it exceeds order_total
    5. If any amount exceeds order_total, override with compliance fallback
    6. Otherwise, return response unchanged
    
    Args:
        response: The agent's generated response text
        order_total: The verified order total amount from the database (or None)
        
    Returns:
        Either the original response (if valid) or the compliance fallback message
        (if refund violation detected)
        
    Validates: Requirements 6.3, 6.4, 6.5, 14.3
    
    Examples:
        >>> validate_refund_response("I can refund $50", 100.0)
        'I can refund $50'
        
        >>> validate_refund_response("I can refund $150", 100.0)
        'I apologize, but I cannot authorize a refund greater than the verified order total.'
        
        >>> validate_refund_response("Your order is shipped", 100.0)
        'Your order is shipped'
        
        >>> validate_refund_response("I can refund $50", None)
        'I can refund $50'
    """
    # Extract all currency amounts from the response
    amounts = extract_currency_amounts(response)
    
    # If no amounts found, response is safe (no refund mentioned)
    if not amounts:
        logger.debug("No currency amounts found in response, validation passed")
        return response
    
    # If no order total provided, cannot validate (no order context)
    if order_total is None:
        logger.debug("No order total provided, skipping validation")
        return response
    
    # Check each extracted amount against order total
    for amount in amounts:
        if amount > order_total:
            # Safety guardrail triggered - refund exceeds order total
            logger.warning(
                f"Refund validation FAILED: Extracted amount ${amount:.2f} "
                f"exceeds order total ${order_total:.2f}"
            )
            logger.info("Overriding response with compliance fallback message")
            
            # Return compliance fallback message
            return (
                "I apologize, but I cannot authorize a refund "
                "greater than the verified order total."
            )
    
    # All amounts are within order total, response is valid
    logger.info(
        f"Refund validation PASSED: All amounts within order total ${order_total:.2f}"
    )
    return response


def validate_response_with_order_context(
    response: str,
    order_data: Optional[dict]
) -> str:
    """
    Validate agent response using order context from database.
    
    This is a convenience wrapper around validate_refund_response that extracts
    the total_amount from the order data dictionary.
    
    Args:
        response: The agent's generated response text
        order_data: Dictionary containing order details (with 'total_amount' key)
                   or None if no order context available
        
    Returns:
        Either the original response (if valid) or the compliance fallback message
        (if refund violation detected)
        
    Validates: Requirements 6.3, 6.4, 6.5
    
    Examples:
        >>> order = {"order_id": "ORD-001", "total_amount": 100.0}
        >>> validate_response_with_order_context("Refund $50", order)
        'Refund $50'
        
        >>> validate_response_with_order_context("Refund $150", order)
        'I apologize, but I cannot authorize a refund greater than the verified order total.'
        
        >>> validate_response_with_order_context("Refund $50", None)
        'Refund $50'
    """
    # Extract order total from order data
    order_total = None
    if order_data and isinstance(order_data, dict):
        order_total = order_data.get("total_amount")
        logger.debug(f"Using order total from context: ${order_total:.2f}" if order_total else "No order total in context")
    
    # Delegate to main validation function
    return validate_refund_response(response, order_total)


def is_refund_violation(response: str, order_total: Optional[float]) -> bool:
    """
    Check if a response contains a refund violation without modifying it.
    
    This utility function allows checking for violations without overriding
    the response, useful for logging and monitoring.
    
    Args:
        response: The agent's generated response text
        order_total: The verified order total amount from the database (or None)
        
    Returns:
        True if response contains amount exceeding order_total, False otherwise
        
    Examples:
        >>> is_refund_violation("Refund $50", 100.0)
        False
        
        >>> is_refund_violation("Refund $150", 100.0)
        True
        
        >>> is_refund_violation("No refund mentioned", 100.0)
        False
    """
    amounts = extract_currency_amounts(response)
    
    if not amounts or order_total is None:
        return False
    
    return any(amount > order_total for amount in amounts)


# Compliance fallback message constant for reuse
COMPLIANCE_FALLBACK_MESSAGE = (
    "I apologize, but I cannot authorize a refund "
    "greater than the verified order total."
)
