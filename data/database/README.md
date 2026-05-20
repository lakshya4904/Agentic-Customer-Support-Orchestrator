# Database Module

This module provides SQLite database management for persistent order storage in the Enterprise Support Agent system.

## Overview

The database module implements:
- **Persistent order storage** using SQLite
- **Parameterized queries** to prevent SQL injection
- **Schema initialization** that creates tables if they don't exist
- **CRUD operations** for order management
- **Secure query functions** that treat all input as untrusted data

## Files

- `db_manager.py` - Core database manager with all CRUD operations
- `__init__.py` - Module initialization and exports
- `test_db_manager.py` - Comprehensive unit tests
- `test_db.py` - Simple integration test script
- `seed_data.py` - Sample data seeding script for development
- `database.db` - SQLite database file (created automatically)

## Database Schema

### Orders Table

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| order_id | TEXT | PRIMARY KEY | Unique order identifier |
| customer_id | TEXT | NOT NULL | Customer identifier |
| product_name | TEXT | NOT NULL | Name of the product |
| quantity | INTEGER | NOT NULL | Quantity ordered |
| status | TEXT | NOT NULL | Order status (pending, shipped, delivered) |
| order_date | TEXT | NOT NULL | Date and time in YYYY-MM-DD HH:MM format |
| total_amount | REAL | NOT NULL | Total order amount in dollars |

## Usage

### Initialize Database

```python
from core.config import get_config
from data.database import initialize_database

# Get database path from configuration
config = get_config()
db_path = config.database.db_path

# Initialize database and schema
db_manager = initialize_database(db_path)
```

### Insert Order

```python
success = db_manager.insert_order(
    order_id="ORD001",
    customer_id="CUST123",
    product_name="Laptop",
    quantity=1,
    status="pending",
    order_date="2024-01-15 14:30",
    total_amount=1299.99
)
```

### Retrieve Order

```python
order = db_manager.get_order_by_id("ORD001")
if order:
    print(f"Order: {order['product_name']}")
    print(f"Total: ${order['total_amount']:.2f}")
else:
    print("Order not found")
```

### Update Order Status

```python
success = db_manager.update_order_status("ORD001", "shipped")
```

### Delete Order

```python
success = db_manager.delete_order("ORD001")
```

### Get All Orders

```python
orders = db_manager.get_all_orders()
for order in orders:
    print(f"{order['order_id']}: {order['product_name']}")
```

## Security Features

### SQL Injection Prevention

All queries use parameterized statements to prevent SQL injection:

```python
# Safe - uses parameterized query
order = db_manager.get_order_by_id("'; DROP TABLE orders; --")
# Returns None instead of executing malicious SQL
```

The database manager treats all input as literal values, not SQL code.

### Error Handling

All database operations include comprehensive error handling:
- Database errors are logged but don't crash the application
- Failed operations return `False` or `None` rather than raising exceptions
- Detailed error messages are logged for debugging

## Testing

### Run Unit Tests

```bash
python -m unittest data.database.test_db_manager -v
```

### Run Integration Test

```bash
python data/database/test_db.py
```

### Seed Sample Data

```bash
python data/database/seed_data.py
```

## Configuration

The database path is configured through the `core.config` module:

```python
# In .env file
DATABASE_PATH=data/database/database.db
```

Or use the default path: `data/database/database.db`

## Requirements Validation

This module validates the following requirements:

- **Requirement 1.1**: Order data stored in SQLite format
- **Requirement 1.2**: Schema initialization on system start
- **Requirement 1.3**: All required order fields included
- **Requirement 1.4**: Complete order record or None returned
- **Requirement 1.5**: Parameterized queries prevent SQL injection

## Logging

The database manager logs all operations:
- Schema initialization
- Order insertions, updates, deletions
- Query results
- Error conditions

Logs are written using Python's standard logging module.
