"""
Database module for Enterprise Support Agent.

This module provides SQLite database management for persistent order storage.
"""

from .db_manager import DatabaseManager, initialize_database

__all__ = ["DatabaseManager", "initialize_database"]
