# 📝 Logging System Guide

## Overview

The application now includes a comprehensive **timestamped logging system** that automatically creates log files whenever an entry-point script is executed.

---

## Features

✅ **Timestamped Log Files** - Each run creates a new log file with timestamp  
✅ **Dual Output** - Logs to both console and file  
✅ **Structured Logging** - Different log levels (DEBUG, INFO, WARNING, ERROR)  
✅ **Detailed File Logs** - Full context with function names and line numbers  
✅ **Simple Console Logs** - Clean, readable console output  
✅ **Event Tracking** - User actions, database operations, policy changes  
✅ **Error Tracing** - Full exception tracebacks in log files  

---

## Log Files

### Location (Nested Structure)
```
logs/
├── gradio_app/
│   ├── gradio_app_20260520_180347.log
│   ├── gradio_app_20260520_183012.log
│   └── gradio_app_20260520_190145.log
├── quick_start/
│   ├── quick_start_20260520_180347.log
│   └── quick_start_20260520_183012.log
└── test_app/
    └── test_app_20260520_180955.log
```

### Naming Convention
```
logs/{app_name}/{app_name}_{YYYYMMDD}_{HHMMSS}.log
```

**Examples:**
- `logs/gradio_app/gradio_app_20260520_180347.log` = Gradio app started on May 20, 2026 at 18:03:47
- `logs/quick_start/quick_start_20260520_190145.log` = Quick start script on May 20, 2026 at 19:01:45

**Benefits:**
- Each application has its own folder
- Easier to find and manage logs
- Cleaner organization
- Simple cleanup (delete entire app folder)

---

## What Gets Logged

### 1. Application Startup
```
======================================================================
Application: gradio_app
Log file: logs\gradio_app_20260520_180347.log
Started at: 2026-05-20 18:03:47
======================================================================

======================================================================
  GRADIO UI STARTUP
======================================================================
  Application: Agentic Customer Support Orchestrator
  Interface: Gradio Web UI
  Database Path: data/database/database.db
  Orders in DB: 6
  Policies in KB: 3
  Server: 0.0.0.0:7860
```

### 2. User Actions
```
👤 User Action: Chat Message | Session: gradio_user_001 | Message: Check order ORD-001...
👤 User Action: Create Order | ID: ORD-007
👤 User Action: Update Order | ID: ORD-002 → Status: Delivered
👤 User Action: Delete Order | ID: ORD-999
👤 User Action: Add Policy | ID: refund_policy
👤 User Action: Remove Policy | ID: old_policy
```

### 3. Agent Responses
```
🤖 Agent Response | Session: gradio_user_001
   User: Check order ORD-001...
   Agent: Order ID: ORD-001, Customer ID: CUST-101...
```

### 4. Database Operations
```
✅ DB Operation: CREATE | Order ORD-007
✅ DB Operation: UPDATE | Order ORD-002 → Delivered
✅ DB Operation: DELETE | Order ORD-001
❌ DB Operation: CREATE | Order ORD-001 (already exists)
❌ DB Operation: DELETE | Order ORD-999 (not found)
```

### 5. Policy Operations
```
✅ Policy Operation: ADD | ID: refund_policy
✅ Policy Operation: REMOVE | ID: old_policy
❌ Policy Operation: REMOVE | ID: nonexistent_policy (not found)
```

### 6. Errors and Warnings
```
⚠️  Create order failed: Missing required fields
❌ Chat error for session user_123: Connection timeout
❌ Fatal error: Database connection failed
```

### 7. Application Shutdown
```
======================================================================
Application shutdown at: 2026-05-20 19:15:32
======================================================================
```

---

## Log Levels

### Console Output (INFO level)
- Clean, readable messages
- User actions and results
- Success/error indicators
- No debug details

### File Output (DEBUG level)
- Everything from console
- Plus: Function names, line numbers
- Plus: Full exception tracebacks
- Plus: Debug messages
- Plus: Detailed context

---

## Log Format

### Console Format
```
HH:MM:SS | LEVEL    | Message
```

**Example:**
```
18:03:47 | INFO     | ✅ Database manager initialized
18:03:52 | WARNING  | ⚠️  Create order failed: Missing required fields
18:04:15 | ERROR    | ❌ Chat error for session user_123: Connection timeout
```

### File Format
```
YYYY-MM-DD HH:MM:SS | LEVEL    | module | function:line | Message
```

**Example:**
```
2026-05-20 18:03:47 | INFO     | gradio_app | <module>:35 | ✅ Database manager initialized
2026-05-20 18:03:52 | WARNING  | gradio_app | create_order:95 | ⚠️  Create order failed: Missing required fields
2026-05-20 18:04:15 | ERROR    | gradio_app | chat_interface:67 | ❌ Chat error for session user_123: Connection timeout
```

---

## Using the Logger in Your Code

### Import the Logger
```python
from utils.app_logger import create_app_logger

# Create logger for your application
app_logger = create_app_logger("my_app")
logger = app_logger.get_logger()
```

### Basic Logging
```python
# Standard logging
logger.info("This is an info message")
logger.warning("This is a warning")
logger.error("This is an error")
logger.debug("This is a debug message")
```

### Structured Logging (Recommended)
```python
# Success/Error/Warning/Info
app_logger.log_success("Operation completed")
app_logger.log_error("Operation failed")
app_logger.log_warning("Potential issue detected")
app_logger.log_info("Informational message")

# Sections and subsections
app_logger.log_section("MAIN SECTION")
app_logger.log_subsection("Subsection Title")

# User actions
app_logger.log_user_action("Create Order", "ORD-001")
app_logger.log_user_action("Chat Message", "Check order status")

# Database operations
app_logger.log_database_operation("INSERT", "Order ORD-001", success=True)
app_logger.log_database_operation("DELETE", "Order ORD-999", success=False)

# Policy operations
app_logger.log_policy_operation("ADD", "refund_policy", success=True)
app_logger.log_policy_operation("REMOVE", "old_policy", success=False)

# Agent responses
app_logger.log_agent_response("session_123", "user message", "agent response")

# Events
app_logger.log_event("USER_LOGIN", "User john_doe logged in")
```

### Exception Logging
```python
try:
    # Some operation
    risky_operation()
except Exception as e:
    app_logger.log_error(f"Operation failed: {e}")
    logger.exception("Full traceback:")  # Logs full stack trace
```

---

## Viewing Logs

### Real-time (Console)
Watch the console while the application runs to see live logs.

### After Execution (File)
```powershell
# View latest log for specific app
type logs\gradio_app\gradio_app_*.log | Select-Object -Last 100

# View specific log
type logs\gradio_app\gradio_app_20260520_180347.log

# Search for errors in all logs
Select-String -Path "logs\**\*.log" -Pattern "ERROR"

# Search for specific order in all logs
Select-String -Path "logs\**\*.log" -Pattern "ORD-001"

# List all log files for an app
dir logs\gradio_app\
```

### Linux/Mac
```bash
# View latest log for specific app
tail -f logs/gradio_app/gradio_app_*.log

# View specific log
cat logs/gradio_app/gradio_app_20260520_180347.log

# Search for errors in all logs
grep -r "ERROR" logs/

# Search for specific order in all logs
grep -r "ORD-001" logs/

# List all log files for an app
ls -la logs/gradio_app/
```

---

## Log Rotation

### Manual Cleanup
```powershell
# Delete logs older than 7 days for specific app
Get-ChildItem logs\gradio_app\*.log | Where-Object {$_.LastWriteTime -lt (Get-Date).AddDays(-7)} | Remove-Item

# Delete entire app's logs
Remove-Item -Recurse logs\gradio_app\

# Delete all old logs across all apps
Get-ChildItem logs\*\*.log -Recurse | Where-Object {$_.LastWriteTime -lt (Get-Date).AddDays(-7)} | Remove-Item
```

### Automatic Cleanup (Optional)
Add to your startup script:
```python
import os
from datetime import datetime, timedelta
from pathlib import Path

def cleanup_old_logs(log_dir="logs", days=7):
    """Delete log files older than specified days."""
    cutoff = datetime.now() - timedelta(days=days)
    for log_file in Path(log_dir).glob("*.log"):
        if datetime.fromtimestamp(log_file.stat().st_mtime) < cutoff:
            log_file.unlink()
            print(f"Deleted old log: {log_file}")

# Run at startup
cleanup_old_logs(days=7)
```

---

## Configuration

### Change Log Levels
```python
import logging

# More verbose console output
app_logger = create_app_logger(
    "my_app",
    console_level=logging.DEBUG  # Show debug messages in console
)

# Less verbose file output
app_logger = create_app_logger(
    "my_app",
    file_level=logging.INFO  # Only INFO and above in file
)
```

### Change Log Directory
```python
app_logger = create_app_logger(
    "my_app",
    log_dir="custom_logs"  # Use custom directory
)
```

---

## Troubleshooting

### Logs not being created
- Check if `logs/` directory exists (created automatically)
- Check file permissions
- Verify logger is initialized before use

### Too many log files
- Implement log rotation (see above)
- Delete old logs manually
- Consider using a log rotation library

### Logs too verbose
- Increase console_level to WARNING or ERROR
- Filter logs when viewing: `grep -v DEBUG logs/*.log`

### Logs missing information
- Decrease file_level to DEBUG
- Add more logging statements in your code
- Use `logger.exception()` for full tracebacks

---

## Best Practices

✅ **Log at entry points** - Initialize logger in main scripts  
✅ **Log user actions** - Track what users do  
✅ **Log errors with context** - Include relevant details  
✅ **Use structured logging** - Use helper methods (log_success, log_error, etc.)  
✅ **Log before and after** - Log operation start and result  
✅ **Include identifiers** - Log order IDs, session IDs, etc.  
✅ **Don't log sensitive data** - Avoid passwords, API keys, PII  
✅ **Clean up old logs** - Implement rotation or cleanup  

❌ **Don't log in loops** - Avoid excessive logging  
❌ **Don't log full responses** - Truncate long content  
❌ **Don't ignore exceptions** - Always log errors  

---

## Example: Full Workflow Logging

```python
from utils.app_logger import create_app_logger

# Initialize
app_logger = create_app_logger("my_app")
logger = app_logger.get_logger()

# Startup
app_logger.log_section("APPLICATION STARTUP")
app_logger.log_success("Database connected")
app_logger.log_success("Agent initialized")

# User action
app_logger.log_user_action("Create Order", "ORD-007")

try:
    # Operation
    result = create_order("ORD-007", ...)
    
    # Success
    app_logger.log_database_operation("CREATE", "Order ORD-007", True)
    app_logger.log_success("Order created successfully")
    
except Exception as e:
    # Error
    app_logger.log_database_operation("CREATE", "Order ORD-007", False)
    app_logger.log_error(f"Failed to create order: {e}")
    logger.exception("Full traceback:")

# Shutdown
app_logger.log_shutdown()
```

---

## Files Created

1. **`utils/app_logger.py`** - Logger module
2. **Updated `gradio_app.py`** - Integrated logging
3. **`logs/`** directory - Auto-created for log files
4. **`LOGGING_GUIDE.md`** - This guide

---

## Summary

Your application now has **comprehensive logging** that:
- Creates timestamped log files for each run
- Tracks all user actions and system events
- Logs errors with full tracebacks
- Provides both console and file output
- Makes debugging and monitoring easy

**Check your logs at:** `logs/gradio_app_YYYYMMDD_HHMMSS.log`

---

**Happy logging!** 📝
