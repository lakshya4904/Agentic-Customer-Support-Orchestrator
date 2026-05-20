"""
Application Logger - Time-based logging for entry-point scripts

This module provides a centralized logging system that creates timestamped
log files whenever an entry-point script (like gradio_app.py) is executed.

Features:
- Timestamped log files (YYYYMMDD_HHMMSS format)
- Separate logs for each application run
- Console and file output
- Structured logging with levels
- Automatic log directory creation
"""

import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Optional


class AppLogger:
    """
    Application logger with timestamped file output.
    
    Creates a new log file for each application run with timestamp in filename.
    """
    
    def __init__(
        self,
        app_name: str,
        log_dir: str = "logs",
        console_level: int = logging.INFO,
        file_level: int = logging.DEBUG
    ):
        """
        Initialize the application logger.
        
        Args:
            app_name: Name of the application (used in log filename)
            log_dir: Directory to store log files
            console_level: Logging level for console output
            file_level: Logging level for file output
        """
        self.app_name = app_name
        
        # Create nested folder structure: logs/app_name/
        self.log_dir = Path(log_dir) / app_name
        self.console_level = console_level
        self.file_level = file_level
        
        # Create log directory if it doesn't exist
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate timestamped log filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_file = self.log_dir / f"{app_name}_{timestamp}.log"
        
        # Create logger
        self.logger = logging.getLogger(app_name)
        self.logger.setLevel(logging.DEBUG)  # Capture all levels
        
        # Remove existing handlers to avoid duplicates
        self.logger.handlers.clear()
        
        # Create formatters
        detailed_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        simple_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(message)s',
            datefmt='%H:%M:%S'
        )
        
        # File handler (detailed logging)
        file_handler = logging.FileHandler(self.log_file, encoding='utf-8')
        file_handler.setLevel(self.file_level)
        file_handler.setFormatter(detailed_formatter)
        self.logger.addHandler(file_handler)
        
        # Console handler (simpler logging)
        console_handler = logging.StreamHandler()
        console_handler.setLevel(self.console_level)
        console_handler.setFormatter(simple_formatter)
        self.logger.addHandler(console_handler)
        
        # Log initialization
        self.logger.info("="*70)
        self.logger.info(f"Application: {app_name}")
        self.logger.info(f"Log file: {self.log_file}")
        self.logger.info(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.logger.info("="*70)
    
    def get_logger(self) -> logging.Logger:
        """Get the configured logger instance."""
        return self.logger
    
    def log_section(self, title: str):
        """Log a section header."""
        self.logger.info("")
        self.logger.info("="*70)
        self.logger.info(f"  {title}")
        self.logger.info("="*70)
    
    def log_subsection(self, title: str):
        """Log a subsection header."""
        self.logger.info("")
        self.logger.info(f"--- {title} ---")
    
    def log_success(self, message: str):
        """Log a success message."""
        self.logger.info(f"✅ {message}")
    
    def log_error(self, message: str):
        """Log an error message."""
        self.logger.error(f"❌ {message}")
    
    def log_warning(self, message: str):
        """Log a warning message."""
        self.logger.warning(f"⚠️  {message}")
    
    def log_info(self, message: str):
        """Log an info message."""
        self.logger.info(f"ℹ️  {message}")
    
    def log_debug(self, message: str):
        """Log a debug message."""
        self.logger.debug(f"🔍 {message}")
    
    def log_event(self, event_type: str, details: str):
        """Log an event with type and details."""
        self.logger.info(f"📌 [{event_type}] {details}")
    
    def log_user_action(self, action: str, details: str = ""):
        """Log a user action."""
        if details:
            self.logger.info(f"👤 User Action: {action} | {details}")
        else:
            self.logger.info(f"👤 User Action: {action}")
    
    def log_agent_response(self, session_id: str, message: str, response_preview: str):
        """Log an agent interaction."""
        self.logger.info(f"🤖 Agent Response | Session: {session_id}")
        self.logger.debug(f"   User: {message[:100]}...")
        self.logger.debug(f"   Agent: {response_preview[:100]}...")
    
    def log_database_operation(self, operation: str, details: str, success: bool):
        """Log a database operation."""
        status = "✅" if success else "❌"
        self.logger.info(f"{status} DB Operation: {operation} | {details}")
    
    def log_policy_operation(self, operation: str, policy_id: str, success: bool):
        """Log a policy operation."""
        status = "✅" if success else "❌"
        self.logger.info(f"{status} Policy Operation: {operation} | ID: {policy_id}")
    
    def log_startup_info(self, info: dict):
        """Log startup information."""
        self.log_section("STARTUP INFORMATION")
        for key, value in info.items():
            self.logger.info(f"  {key}: {value}")
    
    def log_shutdown(self):
        """Log application shutdown."""
        self.logger.info("")
        self.logger.info("="*70)
        self.logger.info(f"Application shutdown at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.logger.info("="*70)


def create_app_logger(
    app_name: str,
    log_dir: str = "logs",
    console_level: int = logging.INFO,
    file_level: int = logging.DEBUG
) -> AppLogger:
    """
    Factory function to create an application logger.
    
    Args:
        app_name: Name of the application
        log_dir: Directory to store log files
        console_level: Logging level for console
        file_level: Logging level for file
        
    Returns:
        Configured AppLogger instance
    """
    return AppLogger(app_name, log_dir, console_level, file_level)


# Example usage
if __name__ == "__main__":
    # Create logger
    app_logger = create_app_logger("test_app")
    logger = app_logger.get_logger()
    
    # Test different log types
    app_logger.log_section("Testing Logger")
    app_logger.log_success("This is a success message")
    app_logger.log_error("This is an error message")
    app_logger.log_warning("This is a warning message")
    app_logger.log_info("This is an info message")
    app_logger.log_debug("This is a debug message")
    
    app_logger.log_subsection("User Actions")
    app_logger.log_user_action("Create Order", "ORD-001")
    app_logger.log_user_action("Chat Message", "Check order status")
    
    app_logger.log_subsection("Database Operations")
    app_logger.log_database_operation("INSERT", "Order ORD-001", True)
    app_logger.log_database_operation("DELETE", "Order ORD-999", False)
    
    app_logger.log_subsection("Policy Operations")
    app_logger.log_policy_operation("ADD", "refund_policy", True)
    app_logger.log_policy_operation("REMOVE", "old_policy", False)
    
    app_logger.log_shutdown()
    
    print(f"\nLog file created: {app_logger.log_file}")
