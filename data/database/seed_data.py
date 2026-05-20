"""
Seed script to populate the database with sample order data.

This script is useful for development and testing purposes.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from core.config import get_config
from data.database.db_manager import initialize_database


def seed_sample_orders():
    """Seed the database with sample order data."""
    print("Seeding database with sample orders...")
    
    # Get configuration
    config = get_config()
    db_path = config.database.db_path
    
    # Initialize database
    db_manager = initialize_database(db_path)
    
    # Sample orders
    sample_orders = [
        {
            "order_id": "ORD001",
            "customer_id": "CUST12345",
            "product_name": "Wireless Headphones",
            "quantity": 1,
            "status": "delivered",
            "order_date": "2024-01-10 14:30",
            "total_amount": 79.99
        },
        {
            "order_id": "ORD002",
            "customer_id": "CUST67890",
            "product_name": "Laptop Stand",
            "quantity": 2,
            "status": "shipped",
            "order_date": "2024-01-12 09:15",
            "total_amount": 49.98
        },
        {
            "order_id": "ORD003",
            "customer_id": "CUST11111",
            "product_name": "USB-C Cable",
            "quantity": 3,
            "status": "pending",
            "order_date": "2024-01-15 16:45",
            "total_amount": 29.97
        },
        {
            "order_id": "ORD004",
            "customer_id": "CUST22222",
            "product_name": "Mechanical Keyboard",
            "quantity": 1,
            "status": "delivered",
            "order_date": "2024-01-08 11:20",
            "total_amount": 129.99
        },
        {
            "order_id": "ORD005",
            "customer_id": "CUST33333",
            "product_name": "Monitor",
            "quantity": 1,
            "status": "shipped",
            "order_date": "2024-01-14 13:00",
            "total_amount": 299.99
        }
    ]
    
    # Insert sample orders
    inserted_count = 0
    for order in sample_orders:
        success = db_manager.insert_order(**order)
        if success:
            inserted_count += 1
            print(f"✓ Inserted order: {order['order_id']}")
        else:
            print(f"✗ Failed to insert order: {order['order_id']} (may already exist)")
    
    print(f"\nSeeding complete! Inserted {inserted_count} orders.")
    
    # Display all orders
    print("\nAll orders in database:")
    all_orders = db_manager.get_all_orders()
    for order in all_orders:
        print(f"  {order['order_id']}: {order['product_name']} - ${order['total_amount']:.2f} ({order['status']})")


if __name__ == "__main__":
    seed_sample_orders()
