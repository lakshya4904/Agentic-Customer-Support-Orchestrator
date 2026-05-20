from datetime import datetime, timedelta
from functools import wraps
import logging
from logging.handlers import TimedRotatingFileHandler
import pathlib
import inspect
import os
import glob
import time
 
 
class GetLogger:
    def __init__(self, log_file_dir, log_file_name, file_handler=False, logger_name=None) -> None:
        if not os.path.exists(log_file_dir):
            pathlib.Path(log_file_dir).mkdir(parents=True, exist_ok=True)
 
        # Use base log file name without timestamp for rotating handler
        log_file_path = os.path.join(log_file_dir, log_file_name)
        formatter_str = '%(asctime)s - %(levelname)s - %(filename)s.%(funcName)s():%(lineno)s - %(message)s'
        logger_name = logger_name if logger_name else __name__

        if file_handler:
            self.logger = logging.getLogger(logger_name)
            
            # Use TimedRotatingFileHandler for daily rotation at midnight
            self.handler = TimedRotatingFileHandler(
                filename=log_file_path,
                when='midnight',
                interval=1,
                backupCount=120,  # Keep 120 days of logs
                encoding='utf-8',
                delay=False,
                utc=False
            )
            
            # Set suffix for rotated files (YYYY-MM-DD format)
            self.handler.suffix = "%Y-%m-%d"
            
            formatter = logging.Formatter(formatter_str)
            self.handler.setFormatter(formatter)
            self.logger.addHandler(self.handler)
            self.logger.setLevel(logging.INFO)
            self.logger.propagate = False  # Prevent log propagation to root logger
            
            # Clean up old log files (older than 60 days)
            self._cleanup_old_logs(log_file_dir, log_file_name, days=60)

        else:
            # For non-file-handler mode, still use timestamp-based naming for backward compatibility
            report_time = datetime.now().strftime("%m-%d-%Y_%H-%M-%S")
            log_file_path_with_timestamp = os.path.join(log_file_dir, f"{report_time}_{log_file_name}")
            
            logging.basicConfig(
                filename=log_file_path_with_timestamp,
                filemode='w',
                format=formatter_str,
                level=logging.INFO
            )
            self.logger = logging.getLogger(logger_name)
        self.logger.propagate = False  # Prevent log propagation to root logger
    
    def _cleanup_old_logs(self, log_dir, base_log_name, days=60):
        """
        Remove log files older than specified days.
        
        Only deletes rotated log files (e.g., worker.log.2024-12-01).
        Does NOT delete the active log file (e.g., worker.log).
        
        Args:
            log_dir: Directory containing log files
            base_log_name: Base name of the log file (e.g., 'worker.log')
            days: Delete files older than this many days (default: 60)
        """
        try:
            cutoff_time = time.time() - (days * 86400)  # days * seconds_per_day
            base_name = os.path.splitext(base_log_name)[0]
            
            # Pattern to match rotated log files (e.g., worker.log.2024-12-01)
            # This pattern specifically targets rotated files, not the active log
            pattern = os.path.join(log_dir, f"{base_name}.log.*")
            
            for log_file in glob.glob(pattern):
                if os.path.isfile(log_file):
                    file_mtime = os.path.getmtime(log_file)
                    if file_mtime < cutoff_time:
                        try:
                            os.remove(log_file)
                        except PermissionError:
                            # File is in use, skip it
                            pass
        except Exception as e:
            # Silently fail to avoid breaking logging initialization
            pass

def apply_logs_to_all_methods(decorator):
    def class_decorator(cls):
        for attr_name in dir(cls):
            if callable(getattr(cls, attr_name)) and (not attr_name.startswith('__') or attr_name == '__init__'):
                original_attr = getattr(cls, attr_name)
                decorated_attr = decorator(original_attr)
                setattr(cls, attr_name, decorated_attr)
        return cls
    return class_decorator


def log(func):
    @wraps(func)
    def wrapper(self, *args, **kwargs):
        logger = getattr(self, 'logger', None)
        
        result = func(self, *args, **kwargs)
        
        if logger:
            sig = inspect.signature(func)
            bound_args = sig.bind(self, *args, **kwargs)
            bound_args.apply_defaults()

            arg_strs = ", ".join(f"{name}: {value!r}" for name, value in bound_args.arguments.items() if name != 'self')
            
            log_message = f"{func.__name__}({arg_strs}) => {result!r}"  # Changed → to =>
            if len(log_message) > 1000:
                log_message = f"{func.__name__}(...) => (output too large)"
            logger.info(log_message)
        
        return result
    return wrapper