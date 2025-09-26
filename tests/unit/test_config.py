"""
Unit tests for configuration loader
Tests configuration loading, validation, and environment variable substitution
"""
import pytest
import os
import tempfile
import yaml
from pathlib import Path
from src.shared.config import ConfigLoader


class TestConfigLoader:
    """Unit tests for configuration loading functionality"""
    
    def test_config_loads_from_default_path(self):
        """Test that config loads from default config.yaml location"""
        config = ConfigLoader()
        
        # Should load successfully without errors
        assert config._config is not None
        
        # Should have main sections
        assert "telemetry" in config._config
        assert "services" in config._config
    
    def test_config_loads_from_custom_path(self):
        """Test that config can load from custom path"""
        # Create temporary config file
        temp_config = {
            "telemetry": {
                "exporter_type": "console",
                "log_level": "DEBUG"
            },
            "services": {
                "hal9000": {"host": "localhost", "port": 8000},
                "dave": {"endpoint": "http://localhost:8000"}
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(temp_config, f)
            temp_path = f.name
        
        try:
            config = ConfigLoader(temp_path)
            
            assert config.get_exporter_type() == "console"
            assert config.get_log_level() == "DEBUG"
            
        finally:
            os.unlink(temp_path)
    
    def test_config_file_not_found_raises_error(self):
        """Test that missing config file raises appropriate error"""
        with pytest.raises(FileNotFoundError, match="Configuration file not found"):
            ConfigLoader("/nonexistent/config.yaml")
    
    def test_invalid_yaml_raises_error(self):
        """Test that invalid YAML raises appropriate error"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write("invalid: yaml: content: [\n")  # Invalid YAML
            temp_path = f.name
        
        try:
            with pytest.raises(ValueError, match="Invalid YAML"):
                ConfigLoader(temp_path)
        finally:
            os.unlink(temp_path)
    
    def test_environment_variable_substitution(self):
        """Test that environment variables are properly substituted"""
        # Set test environment variable
        os.environ["TEST_TOKEN"] = "test_secret_token"
        os.environ["TEST_PORT"] = "9000"
        
        temp_config = {
            "telemetry": {
                "headers": {
                    "X-Token": "${TEST_TOKEN}",
                    "X-Port": "${TEST_PORT}"
                }
            },
            "services": {
                "hal9000": {"port": "${TEST_PORT}"}
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(temp_config, f)
            temp_path = f.name
        
        try:
            config = ConfigLoader(temp_path)
            headers = config.get_telemetry_headers()
            
            assert headers["X-Token"] == "test_secret_token"
            assert headers["X-Port"] == "9000"
            
        finally:
            os.unlink(temp_path)
            # Clean up environment variables
            del os.environ["TEST_TOKEN"]
            del os.environ["TEST_PORT"]
    
    def test_environment_variable_with_default(self):
        """Test environment variable substitution with default values"""
        temp_config = {
            "telemetry": {
                "headers": {
                    "X-Token": "${NONEXISTENT_TOKEN:-default_token}",
                    "X-Endpoint": "${NONEXISTENT_ENDPOINT:-http://localhost:4317}"
                }
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(temp_config, f)
            temp_path = f.name
        
        try:
            config = ConfigLoader(temp_path)
            headers = config.get_telemetry_headers()
            
            assert headers["X-Token"] == "default_token"
            assert headers["X-Endpoint"] == "http://localhost:4317"
            
        finally:
            os.unlink(temp_path)
    
    def test_environment_variable_missing_no_default_raises_error(self):
        """Test that missing environment variable without default raises error"""
        temp_config = {
            "telemetry": {
                "headers": {
                    "X-Token": "${DEFINITELY_NONEXISTENT_VAR}"
                }
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(temp_config, f)
            temp_path = f.name
        
        try:
            with pytest.raises(ValueError, match="Environment variable .* not found"):
                ConfigLoader(temp_path)
        finally:
            os.unlink(temp_path)
    
    def test_get_telemetry_config(self):
        """Test telemetry configuration access"""
        config = ConfigLoader()
        telemetry_config = config.get_telemetry_config()
        
        assert isinstance(telemetry_config, dict)
        # Should have expected keys from default config
        expected_keys = ["exporter_type", "trace_sampling_rate", "log_level"]
        for key in expected_keys:
            assert key in telemetry_config
    
    def test_get_service_config(self):
        """Test service configuration access"""
        config = ConfigLoader()
        
        # Test hal9000 config
        hal9000_config = config.get_service_config("hal9000")
        assert isinstance(hal9000_config, dict)
        assert "host" in hal9000_config
        assert "port" in hal9000_config
        
        # Test Dave config
        dave_config = config.get_service_config("dave")
        assert isinstance(dave_config, dict)
        assert "endpoint" in dave_config
        assert "target_service_name" in dave_config
    
    def test_get_service_config_nonexistent_raises_error(self):
        """Test that nonexistent service raises error"""
        config = ConfigLoader()
        
        with pytest.raises(ValueError, match="Service 'nonexistent' not found"):
            config.get_service_config("nonexistent")
    
    def test_get_workload_intensity_validation(self):
        """Test workload intensity validation"""
        config = ConfigLoader()
        intensity = config.get_workload_intensity()
        
        # Should be within valid range
        assert 0.1 <= intensity <= 1.0
    
    def test_get_workload_intensity_invalid_raises_error(self):
        """Test that invalid workload intensity raises error"""
        temp_config = {
            "services": {
                "hal9000": {
                    "host": "localhost",
                    "port": 8000,
                    "workload_intensity": 1.5  # Invalid: too high
                }
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(temp_config, f)
            temp_path = f.name
        
        try:
            config = ConfigLoader(temp_path)
            with pytest.raises(ValueError, match="Workload intensity must be between 0.1 and 1.0"):
                config.get_workload_intensity()
        finally:
            os.unlink(temp_path)
    
    def test_get_trace_sampling_rate(self):
        """Test trace sampling rate access"""
        config = ConfigLoader()
        sampling_rate = config.get_trace_sampling_rate()
        
        assert isinstance(sampling_rate, float)
        assert 0.0 <= sampling_rate <= 1.0
    
    def test_get_request_interval(self):
        """Test request interval access"""
        config = ConfigLoader()
        interval = config.get_request_interval()
        
        assert isinstance(interval, float)
        assert interval > 0
    
    def test_config_reload(self):
        """Test configuration reload functionality"""
        config = ConfigLoader()
        original_exporter = config.get_exporter_type()
        
        # Reload should work without errors
        config.reload()
        
        # Should still have same value after reload
        assert config.get_exporter_type() == original_exporter
    
    def test_global_config_singleton(self):
        """Test that global config instance is singleton"""
        from src.shared.config import get_config, reload_config
        
        config1 = get_config()
        config2 = get_config()
        
        # Should be the same instance
        assert config1 is config2
        
        # Reload should work
        reload_config()
        
        config3 = get_config()
        # Should be a new instance after reload
        assert config3 is not config1
    
    def test_nested_environment_variable_substitution(self):
        """Test environment variable substitution in nested structures"""
        os.environ["NESTED_TEST_VALUE"] = "nested_result"
        
        temp_config = {
            "telemetry": {
                "headers": {
                    "nested": {
                        "deep_value": "${NESTED_TEST_VALUE}"
                    }
                }
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(temp_config, f)
            temp_path = f.name
        
        try:
            config = ConfigLoader(temp_path)
            headers = config.get_telemetry_headers()
            
            assert headers["nested"]["deep_value"] == "nested_result"
            
        finally:
            os.unlink(temp_path)
            del os.environ["NESTED_TEST_VALUE"]
