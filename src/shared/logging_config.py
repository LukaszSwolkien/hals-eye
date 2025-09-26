"""
Structured logging configuration for hals-eye demo application
Provides contextual logging with OpenTelemetry correlation and security filtering
"""
import logging
import logging.config
import sys
from typing import Dict, Any, Optional
import json
from datetime import datetime, timezone
import os
from opentelemetry import trace

import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.shared.config import get_config


class StructuredFormatter(logging.Formatter):
    """Custom formatter for structured JSON logging with OpenTelemetry correlation"""
    
    def __init__(self, service_name: str):
        super().__init__()
        self.service_name = service_name
        
        # Sensitive field patterns to filter out
        self.sensitive_patterns = [
            'password', 'token', 'key', 'secret', 'auth', 
            'credential', 'api_key', 'access_token'
        ]
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as structured JSON"""
        # Get OpenTelemetry trace context
        span = trace.get_current_span()
        trace_id = ""
        span_id = ""
        
        if span and span.is_recording():
            span_context = span.get_span_context()
            trace_id = format(span_context.trace_id, '032x') if span_context.trace_id else ""
            span_id = format(span_context.span_id, '016x') if span_context.span_id else ""
        
        # Build structured log entry
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "service": self.service_name,
            "logger": record.name,
            "message": record.getMessage(),
            "trace_id": trace_id,
            "span_id": span_id
        }
        
        # Add extra fields if present
        if hasattr(record, 'extra_fields'):
            extra_fields = record.extra_fields
            if isinstance(extra_fields, dict):
                # Filter sensitive information
                filtered_fields = self._filter_sensitive_data(extra_fields)
                log_entry.update(filtered_fields)
        
        # Add exception information if present
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)
        
        # Add file location for debug level
        if record.levelno <= logging.DEBUG:
            log_entry["file"] = f"{record.filename}:{record.lineno}"
            log_entry["function"] = record.funcName
        
        return json.dumps(log_entry, default=str)
    
    def _filter_sensitive_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Filter out sensitive information from log data"""
        filtered = {}
        
        for key, value in data.items():
            # Check if key matches sensitive patterns
            key_lower = key.lower()
            is_sensitive = any(pattern in key_lower for pattern in self.sensitive_patterns)
            
            if is_sensitive:
                filtered[key] = "[REDACTED]"
            elif isinstance(value, dict):
                # Recursively filter nested dictionaries
                filtered[key] = self._filter_sensitive_data(value)
            elif isinstance(value, list):
                # Filter list items if they're dictionaries
                filtered[key] = [
                    self._filter_sensitive_data(item) if isinstance(item, dict) else item
                    for item in value
                ]
            else:
                filtered[key] = value
        
        return filtered


class ContextLogger:
    """Logger wrapper that provides contextual information and structured logging"""
    
    def __init__(self, service_name: str, logger_name: str):
        self.service_name = service_name
        self.logger = logging.getLogger(logger_name)
        
    def _log_with_context(self, level: int, msg: str, extra_fields: Optional[Dict[str, Any]] = None):
        """Log message with contextual information"""
        if extra_fields is None:
            extra_fields = {}
        
        # Create log record with extra fields
        record = self.logger.makeRecord(
            name=self.logger.name,
            level=level,
            fn="",
            lno=0,
            msg=msg,
            args=(),
            exc_info=None
        )
        
        # Add extra fields to record
        record.extra_fields = extra_fields
        
        # Log the record
        self.logger.handle(record)
    
    def debug(self, msg: str, **kwargs):
        """Log debug message with context"""
        self._log_with_context(logging.DEBUG, msg, kwargs)
    
    def info(self, msg: str, **kwargs):
        """Log info message with context"""
        self._log_with_context(logging.INFO, msg, kwargs)
    
    def warning(self, msg: str, **kwargs):
        """Log warning message with context"""
        self._log_with_context(logging.WARNING, msg, kwargs)
    
    def error(self, msg: str, **kwargs):
        """Log error message with context"""
        self._log_with_context(logging.ERROR, msg, kwargs)
    
    def critical(self, msg: str, **kwargs):
        """Log critical message with context"""
        self._log_with_context(logging.CRITICAL, msg, kwargs)


def setup_logging(service_name: str) -> None:
    """Setup structured logging for the application"""
    config = get_config()
    log_level = config.get_log_level()
    
    # Create structured formatter
    formatter = StructuredFormatter(service_name)
    
    # Configure console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    
    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, log_level),
        handlers=[console_handler],
        format="%(message)s"  # StructuredFormatter handles the actual formatting
    )
    
    # Suppress noisy third-party loggers
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    
    # Configure OpenTelemetry logging
    logging.getLogger("opentelemetry").setLevel(logging.WARNING)


def get_logger(service_name: str, logger_name: str) -> ContextLogger:
    """Get a context-aware logger instance"""
    return ContextLogger(service_name, logger_name)


def log_operation_start(logger: ContextLogger, operation_type: str, **params):
    """Log the start of an operation with parameters"""
    logger.info(
        f"Starting {operation_type} operation",
        operation_type=operation_type,
        operation_status="started",
        **params
    )


def log_operation_complete(logger: ContextLogger, operation_type: str, 
                         execution_time_ms: float, **result_data):
    """Log the completion of an operation with results"""
    logger.info(
        f"Completed {operation_type} operation",
        operation_type=operation_type,
        operation_status="completed",
        execution_time_ms=execution_time_ms,
        **result_data
    )


def log_operation_error(logger: ContextLogger, operation_type: str, error: Exception, **context):
    """Log an operation error with context"""
    logger.error(
        f"Error in {operation_type} operation: {str(error)}",
        operation_type=operation_type,
        operation_status="error",
        error_type=type(error).__name__,
        error_message=str(error),
        **context
    )
