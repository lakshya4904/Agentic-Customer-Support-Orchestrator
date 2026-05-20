"""
Database Manager Module

This module provides SQLite database initialization and query functions for the Enterprise Support Agent.
It implements persistent order storage with parameterized queries to prevent SQL injection.

Validates: Requirements 1.1, 1.2, 1.3, 1.4, 1.5
"""

import sqlite3
import logging
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime
from contextlib import contextmanager

# Configure logging
logger = logging.getLogger(__name__)


class DatabaseManager:
    """
    Manages SQLite database operations for order storage.
    
    This class provides initialization, schema creation, and parameterized query functions
    to ensure secure and reliable order data persistence.
    
    Validates: Requirements 1.1, 1.2, 1.3, 1.4, 1.5
    """
    
    def __init__(self, db_path: str):
        """
        Initialize the database manager.
        
        Args:
            db_path: Path to the SQLite database file
        """
        self.db_path = db_path
        self._ensure_directory_exists()
        logger.info(f"DatabaseManager initialized with path: {self.db_path}")
    
    def _ensure_directory_exists(self) -> None:
        """Ensure the database directory exists."""
        db_dir = Path(self.db_path).parent
        db_dir.mkdir(parents=True, exist_ok=True)
        logger.debug(f"Database directory ensured: {db_dir}")
    
    @contextmanager
    def _get_connection(self):
        """
        Context manager for database connections.
        
        Yields:
            sqlite3.Connection: Database connection
        """
        conn = None
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row  # Enable column access by name
            yield conn
            conn.commit()
        except sqlite3.Error as e:
            if conn:
                conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            if conn:
                conn.close()
    
    def initialize_schema(self) -> None:
        """
        Initialize the database schema if it does not exist.
        
        Creates the orders table with all required fields:
        - order_id: Unique order identifier (TEXT PRIMARY KEY)
        - customer_id: Customer identifier (TEXT NOT NULL)
        - product_name: Name of the product (TEXT NOT NULL)
        - quantity: Quantity ordered (INTEGER NOT NULL)
        - status: Order status (TEXT NOT NULL)
        - order_date: Date and time of order (TEXT NOT NULL)
        - total_amount: Total order amount in dollars (REAL NOT NULL)
        
        Validates: Requirements 1.2, 1.3
        """
        schema_sql = """
        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            customer_id TEXT NOT NULL,
            product_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            status TEXT NOT NULL,
            order_date TEXT NOT NULL,
            total_amount REAL NOT NULL
        )
        """
        
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(schema_sql)
                logger.info("Database schema initialized successfully")
        except sqlite3.Error as e:
            logger.error(f"Failed to initialize schema: {e}")
            raise
    
    def get_order_by_id(self, order_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve an order by its order_id using parameterized query.
        
        This method uses parameterized queries to prevent SQL injection attacks.
        Any string containing SQL injection patterns will be treated as a literal value.
        
        Args:
            order_id: The order identifier to search for
            
        Returns:
            Dictionary containing order details if found, None otherwise
            
        Validates: Requirements 1.4, 1.5
        """
        query = """
        SELECT order_id, customer_id, product_name, quantity, status, order_date, total_amount
        FROM orders
        WHERE order_id = ?
        """
        
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                # Parameterized query prevents SQL injection
                cursor.execute(query, (order_id,))
                row = cursor.fetchone()
                
                if row:
                    # Convert Row object to dictionary
                    order = {
                        "order_id": row["order_id"],
                        "customer_id": row["customer_id"],
                        "product_name": row["product_name"],
                        "quantity": row["quantity"],
                        "status": row["status"],
                        "order_date": row["order_date"],
                        "total_amount": row["total_amount"]
                    }
                    logger.info(f"Order found: {order_id}")
                    return order
                else:
                    logger.info(f"Order not found: {order_id}")
                    return None
                    
        except sqlite3.Error as e:
            logger.error(f"Error retrieving order {order_id}: {e}")
            return None
    
    def insert_order(
        self,
        order_id: str,
        customer_id: str,
        product_name: str,
        quantity: int,
        status: str,
        order_date: str,
        total_amount: float
    ) -> bool:
        """
        Insert a new order into the database using parameterized query.
        
        Args:
            order_id: Unique order identifier
            customer_id: Customer identifier
            product_name: Name of the product
            quantity: Quantity ordered
            status: Order status (e.g., 'pending', 'shipped', 'delivered')
            order_date: Date and time of order in YYYY-MM-DD HH:MM format
            total_amount: Total order amount in dollars
            
        Returns:
            True if insertion successful, False otherwise
            
        Validates: Requirements 1.5
        """
        query = """
        INSERT INTO orders (order_id, customer_id, product_name, quantity, status, order_date, total_amount)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                # Parameterized query prevents SQL injection
                cursor.execute(
                    query,
                    (order_id, customer_id, product_name, quantity, status, order_date, total_amount)
                )
                logger.info(f"Order inserted successfully: {order_id}")
                return True
                
        except sqlite3.IntegrityError as e:
            logger.warning(f"Order {order_id} already exists: {e}")
            return False
        except sqlite3.Error as e:
            logger.error(f"Error inserting order {order_id}: {e}")
            return False
    
    def update_order_status(self, order_id: str, new_status: str) -> bool:
        """
        Update the status of an existing order using parameterized query.
        
        Args:
            order_id: The order identifier to update
            new_status: The new status value
            
        Returns:
            True if update successful, False otherwise
            
        Validates: Requirements 1.5
        """
        query = """
        UPDATE orders
        SET status = ?
        WHERE order_id = ?
        """
        
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                # Parameterized query prevents SQL injection
                cursor.execute(query, (new_status, order_id))
                
                if cursor.rowcount > 0:
                    logger.info(f"Order {order_id} status updated to {new_status}")
                    return True
                else:
                    logger.warning(f"Order {order_id} not found for status update")
                    return False
                    
        except sqlite3.Error as e:
            logger.error(f"Error updating order {order_id}: {e}")
            return False
    
    def delete_order(self, order_id: str) -> bool:
        """
        Delete an order from the database using parameterized query.
        
        Args:
            order_id: The order identifier to delete
            
        Returns:
            True if deletion successful, False otherwise
            
        Validates: Requirements 1.5
        """
        query = """
        DELETE FROM orders
        WHERE order_id = ?
        """
        
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                # Parameterized query prevents SQL injection
                cursor.execute(query, (order_id,))
                
                if cursor.rowcount > 0:
                    logger.info(f"Order {order_id} deleted successfully")
                    return True
                else:
                    logger.warning(f"Order {order_id} not found for deletion")
                    return False
                    
        except sqlite3.Error as e:
            logger.error(f"Error deleting order {order_id}: {e}")
            return False
    
    def get_all_orders(self) -> list[Dict[str, Any]]:
        """
        Retrieve all orders from the database.
        
        Returns:
            List of dictionaries containing order details
        """
        query = """
        SELECT order_id, customer_id, product_name, quantity, status, order_date, total_amount
        FROM orders
        ORDER BY order_date DESC
        """
        
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query)
                rows = cursor.fetchall()
                
                orders = [
                    {
                        "order_id": row["order_id"],
                        "customer_id": row["customer_id"],
                        "product_name": row["product_name"],
                        "quantity": row["quantity"],
                        "status": row["status"],
                        "order_date": row["order_date"],
                        "total_amount": row["total_amount"]
                    }
                    for row in rows
                ]
                
                logger.info(f"Retrieved {len(orders)} orders")
                return orders
                
        except sqlite3.Error as e:
            logger.error(f"Error retrieving all orders: {e}")
            return []


def initialize_database(db_path: str) -> DatabaseManager:
    """
    Initialize the database and return a DatabaseManager instance.
    
    This is a convenience function that creates a DatabaseManager and initializes
    the schema in one step.
    
    Args:
        db_path: Path to the SQLite database file
        
    Returns:
        DatabaseManager instance with initialized schema
        
    Validates: Requirements 1.1, 1.2
    """
    db_manager = DatabaseManager(db_path)
    db_manager.initialize_schema()
    return db_manager
