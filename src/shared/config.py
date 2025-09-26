"""
Configuration loader for hals-eye demo application
Loads settings from config.yaml with environment variable substitution
"""
import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
import re


class ConfigLoader:
    """Loads and manages application configuration from YAML file"""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize configuration loader
        
        Args:
            config_path: Path to config.yaml file. Defaults to project root.
        """
        if config_path is None:
            # Default to config.yaml in project root
            project_root = Path(__file__).parent.parent.parent
            config_path = project_root / "config.yaml"
        
        self.config_path = Path(config_path)
        self._config: Dict[str, Any] = {}
        self._load_config()
    
    def _load_config(self) -> None:
        """Load configuration from YAML file with environment variable substitution"""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")
        
        try:
            with open(self.config_path, 'r') as file:
                raw_config = yaml.safe_load(file)
            
            # Substitute environment variables
            self._config = self._substitute_env_vars(raw_config)
            
        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML in configuration file: {e}")
        except Exception as e:
            raise RuntimeError(f"Failed to load configuration: {e}")
    
    def _substitute_env_vars(self, obj: Any) -> Any:
        """
        Recursively substitute environment variables in configuration values
        Supports ${VAR_NAME:-default_value} syntax
        """
        if isinstance(obj, dict):
            return {key: self._substitute_env_vars(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._substitute_env_vars(item) for item in obj]
        elif isinstance(obj, str):
            return self._substitute_env_var_string(obj)
        else:
            return obj
    
    def _substitute_env_var_string(self, value: str) -> str:
        """Substitute environment variables in a string value"""
        # Pattern matches ${VAR_NAME} or ${VAR_NAME:-default_value}
        pattern = r'\$\{([^}]+)\}'
        
        def replace_var(match):
            var_expr = match.group(1)
            
            # Handle default value syntax: VAR_NAME:-default_value
            if ':-' in var_expr:
                var_name, default_value = var_expr.split(':-', 1)
                return os.environ.get(var_name, default_value)
            else:
                var_name = var_expr
                env_value = os.environ.get(var_name)
                if env_value is None:
                    raise ValueError(f"Environment variable {var_name} not found and no default provided")
                return env_value
        
        return re.sub(pattern, replace_var, value)
    
    def get_telemetry_config(self) -> Dict[str, Any]:
        """Get telemetry configuration section"""
        return self._config.get('telemetry', {})
    
    def get_service_config(self, service_name: str) -> Dict[str, Any]:
        """Get configuration for a specific service"""
        services = self._config.get('services', {})
        if service_name not in services:
            raise ValueError(f"Service '{service_name}' not found in configuration")
        return services[service_name]
    
    def get_hal9000_config(self) -> Dict[str, Any]:
        """Get hal9000 service configuration"""
        return self.get_service_config('hal9000')
    
    def get_dave_config(self) -> Dict[str, Any]:
        """Get Dave client configuration"""
        return self.get_service_config('dave')
    
    def get_exporter_type(self) -> str:
        """Get telemetry exporter type (otlp or console)"""
        return self.get_telemetry_config().get('exporter_type', 'console')
    
    def get_trace_sampling_rate(self) -> float:
        """Get trace sampling rate (0.0 to 1.0)"""
        return float(self.get_telemetry_config().get('trace_sampling_rate', 1.0))
    
    def get_log_level(self) -> str:
        """Get log level (DEBUG, INFO, WARNING, ERROR)"""
        return self.get_telemetry_config().get('log_level', 'INFO')
    
    def get_ingest_endpoint(self) -> str:
        """Get telemetry ingest endpoint"""
        return self.get_telemetry_config().get('ingest_endpoint', '')
    
    def get_telemetry_headers(self) -> Dict[str, str]:
        """Get telemetry headers for authentication"""
        return self.get_telemetry_config().get('headers', {})
    
    def get_workload_intensity(self) -> float:
        """Get workload intensity setting for hal9000"""
        hal9000_config = self.get_hal9000_config()
        intensity = hal9000_config.get('workload_intensity', 0.5)
        
        # Validate workload intensity bounds
        if not 0.1 <= intensity <= 1.0:
            raise ValueError(f"Workload intensity must be between 0.1 and 1.0, got {intensity}")
        
        return float(intensity)
    
    def get_request_interval(self) -> float:
        """Get request interval for Dave client"""
        dave_config = self.get_dave_config()
        return float(dave_config.get('request_interval', 2.0))
    
    def reload(self) -> None:
        """Reload configuration from file"""
        self._load_config()


# Global configuration instance
_config_instance: Optional[ConfigLoader] = None


def get_config() -> ConfigLoader:
    """Get global configuration instance (singleton pattern)"""
    global _config_instance
    if _config_instance is None:
        _config_instance = ConfigLoader()
    return _config_instance


def reload_config() -> None:
    """Reload global configuration from file"""
    global _config_instance
    if _config_instance is not None:
        _config_instance.reload()
    else:
        _config_instance = ConfigLoader()
