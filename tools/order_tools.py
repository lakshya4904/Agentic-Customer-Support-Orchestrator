"""
Order management tools for customer support system.
"""

from typing import Optional, List, Dict
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Order:
    """Represents a customer order."""
    order_id: str
    customer_id: str
    product_name: str
    quantity: int
    status: str
    order_date: datetime
    total_amount: float

    def __repr__(self) -> str:
        return (f"Order(order_id='{self.order_id}', customer_id='{self.customer_id}', "
                f"product_name='{self.product_name}', status='{self.status}')")


# Simulated database of orders
ORDERS_DB: Dict[str, Order] = {
    "ORD-001": Order(
        order_id="ORD-001",
        customer_id="CUST-101",
        product_name="Laptop Pro 15",
        quantity=1,
        status="Delivered",
        order_date=datetime(2026, 4, 15, 10, 30),
        total_amount=1299.99
    ),
    "ORD-002": Order(
        order_id="ORD-002",
        customer_id="CUST-102",
        product_name="Wireless Mouse",
        quantity=2,
        status="Shipped",
        order_date=datetime(2026, 5, 1, 14, 20),
        total_amount=49.98
    ),
    "ORD-003": Order(
        order_id="ORD-003",
        customer_id="CUST-103",
        product_name="USB-C Hub",
        quantity=1,
        status="Processing",
        order_date=datetime(2026, 5, 3, 9, 15),
        total_amount=79.99
    ),
    "ORD-004": Order(
        order_id="ORD-004",
        customer_id="CUST-104",
        product_name="Mechanical Keyboard",
        quantity=1,
        status="Shipped",
        order_date=datetime(2026, 4, 28, 16, 45),
        total_amount=159.99
    ),
    "ORD-005": Order(
        order_id="ORD-005",
        customer_id="CUST-105",
        product_name="Monitor 27 inch",
        quantity=1,
        status="Delivered",
        order_date=datetime(2026, 4, 10, 11, 0),
        total_amount=399.99
    ),
    "ORD-006": Order(
        order_id="ORD-006",
        customer_id="CUST-106",
        product_name="Webcam HD",
        quantity=1,
        status="Processing",
        order_date=datetime(2026, 5, 4, 13, 30),
        total_amount=89.99
    ),
}


def get_order_status(order_id: str) -> str:
    """
    Simulates a database lookup to retrieve order status.
    
    Args:
        order_id: The unique identifier for the order
        
    Returns:
        The status of the order (e.g., "Shipped", "Processing", "Delivered")
        Returns "Order not found" if the order_id doesn't exist
        
    Examples:
        >>> get_order_status("ORD-001")
        'Delivered'
        >>> get_order_status("ORD-002")
        'Shipped'
        >>> get_order_status("ORD-999")
        'Order not found'
    """
    order = ORDERS_DB.get(order_id)
    if order:
        return order.status
    return "Order not found"


def get_order_details(order_id: str) -> Optional[Order]:
    """
    Retrieves complete order details.
    
    Args:
        order_id: The unique identifier for the order
        
    Returns:
        Order object if found, None otherwise
    """
    return ORDERS_DB.get(order_id)


def get_all_orders() -> List[Order]:
    """
    Retrieves all orders from the database.
    
    Returns:
        List of all Order objects
    """
    return list(ORDERS_DB.values())


def get_orders_by_status(status: str) -> List[Order]:
    """
    Retrieves all orders with a specific status.
    
    Args:
        status: The status to filter by (e.g., "Shipped", "Processing", "Delivered")
        
    Returns:
        List of Order objects matching the status
    """
    return [order for order in ORDERS_DB.values() if order.status.lower() == status.lower()]


def get_orders_by_customer(customer_id: str) -> List[Order]:
    """
    Retrieves all orders for a specific customer.
    
    Args:
        customer_id: The unique identifier for the customer
        
    Returns:
        List of Order objects for the customer
    """
    return [order for order in ORDERS_DB.values() if order.customer_id == customer_id]


# Example usage
if __name__ == "__main__":
    # Test get_order_status
    print("Testing get_order_status:")
    print(f"ORD-001 status: {get_order_status('ORD-001')}")
    print(f"ORD-002 status: {get_order_status('ORD-002')}")
    print(f"ORD-003 status: {get_order_status('ORD-003')}")
    print(f"ORD-999 status: {get_order_status('ORD-999')}")
    
    print("\nAll orders:")
    for order in get_all_orders():
        print(f"  {order}")
    
    print("\nShipped orders:")
    for order in get_orders_by_status("Shipped"):
        print(f"  {order}")
