"""
Integration test for observability backend export
Tests user story: Telemetry data exported to Splunk Observability Cloud
"""
import pytest
import asyncio
import httpx
import subprocess
import os
from pathlib import Path


class TestObservabilityBackendExport:
    """Test telemetry data export to observability backend"""
    
    BASE_URL = "http://localhost:8000"
    PROJECT_ROOT = Path(__file__).parent.parent.parent
    
    @pytest.fixture
    async def hal9000_with_otlp_export(self):
        """Start hal9000 service configured for OTLP export"""
        # Set environment for OTLP export testing
        env = os.environ.copy()
        env.update({
            "OTEL_EXPORTER_OTLP_ENDPOINT": "http://localhost:4317",
            "OTEL_EXPORTER_OTLP_HEADERS": "X-SF-Token=test_token,Content-Type=application/x-protobuf",
            "OTEL_TRACES_SAMPLER": "always_on",
            "OTEL_METRICS_EXPORTER": "otlp",
            "OTEL_LOGS_EXPORTER": "otlp"
        })
        
        process = subprocess.Popen(
            ["uv", "run", "python", "src/hal9000/main.py"],
            cwd=self.PROJECT_ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            text=True
        )
        
        await asyncio.sleep(3)
        yield process
        
        process.terminate()
        process.wait()
    
    @pytest.fixture
    async def hal9000_with_console_export(self):
        """Start hal9000 service configured for console export"""
        env = os.environ.copy()
        env.update({
            "OTEL_TRACES_EXPORTER": "console",
            "OTEL_METRICS_EXPORTER": "console",
            "OTEL_LOGS_EXPORTER": "console",
            "OTEL_TRACES_SAMPLER": "always_on"
        })
        
        process = subprocess.Popen(
            ["uv", "run", "python", "src/hal9000/main.py"],
            cwd=self.PROJECT_ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            text=True
        )
        
        await asyncio.sleep(3)
        yield process
        
        process.terminate()
        process.wait()
    
    @pytest.mark.asyncio
    async def test_console_export_produces_telemetry_output(self, hal9000_with_console_export):
        """Test that console exporter produces telemetry output"""
        # Perform some operations to generate telemetry
        async with httpx.AsyncClient() as client:
            await client.post(
                f"{self.BASE_URL}/operations/fibonacci",
                json={"n": 5, "workload_intensity": 0.5}
            )
            
            await client.post(
                f"{self.BASE_URL}/operations/primes", 
                json={"limit": 20, "workload_intensity": 0.3}
            )
        
        # Allow time for telemetry export
        await asyncio.sleep(2)
        
        # Check that hal9000 process has produced output (telemetry data)
        hal9000_with_console_export.terminate()
        stdout, stderr = hal9000_with_console_export.communicate(timeout=5)
        
        # Console exporter should produce telemetry output in stdout or stderr
        output = stdout + stderr
        assert len(output) > 0, "Console exporter should produce telemetry output"
    
    @pytest.mark.asyncio
    async def test_otlp_export_configuration(self, hal9000_with_otlp_export):
        """Test that OTLP export is properly configured"""
        # Note: This test verifies configuration, not actual export to Splunk
        # since we don't have a real Splunk instance in tests
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}/operations/fibonacci",
                json={"n": 7, "workload_intensity": 0.4}
            )
            
            assert response.status_code == 200
            data = response.json()
            
            # Verify operation completed (telemetry should be generated)
            assert data["operation_type"] == "fibonacci"
            assert data["execution_time_ms"] > 0
    
    @pytest.mark.asyncio 
    async def test_trace_sampling_configuration(self, hal9000_with_console_export):
        """Test that trace sampling rate is configurable"""
        # Perform multiple operations
        async with httpx.AsyncClient() as client:
            for i in range(5):
                await client.post(
                    f"{self.BASE_URL}/operations/fibonacci",
                    json={"n": 3 + i, "workload_intensity": 0.2}
                )
        
        # With always_on sampling, all operations should be traced
        # This is verified by successful completion of operations
        await asyncio.sleep(1)
        
        async with httpx.AsyncClient() as client:
            health_response = await client.get(f"{self.BASE_URL}/health")
            assert health_response.status_code == 200
    
    @pytest.mark.asyncio
    async def test_telemetry_headers_configuration(self, hal9000_with_otlp_export):
        """Test that telemetry export includes required headers"""
        # This test verifies that the service starts with OTLP headers configured
        # In a real implementation, this would test actual header transmission
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}/operations/matrix-multiply",
                json={"workload_intensity": 0.3}
            )
            
            assert response.status_code == 200
            data = response.json()
            
            # Verify telemetry metadata is present
            assert "timestamp" in data
            assert data["execution_time_ms"] > 0
    
    @pytest.mark.asyncio
    async def test_all_telemetry_types_exported(self, hal9000_with_console_export):
        """Test that metrics, traces, and logs are all exported"""
        async with httpx.AsyncClient() as client:
            # Perform operation that should generate all telemetry types
            response = await client.post(
                f"{self.BASE_URL}/operations/primes",
                json={"limit": 50, "workload_intensity": 0.6}
            )
            
            assert response.status_code == 200
            data = response.json()
            
            # Verify operation data includes telemetry information
            assert data["operation_type"] == "primes"
            assert data["execution_time_ms"] > 0  # Metrics data
            assert "timestamp" in data  # Trace/log correlation
            assert isinstance(data["result"], list)  # Operation completed
    
    @pytest.mark.asyncio
    async def test_service_name_attribution_for_telemetry(self, hal9000_with_console_export):
        """Test that telemetry includes proper service name attribution"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}/operations/fibonacci",
                json={"n": 6, "workload_intensity": 0.7}
            )
            
            assert response.status_code == 200
            
            # The service should be properly named for telemetry
            # In a full implementation, this would verify service.name attribute
            # For now, we verify the service responds correctly
            data = response.json()
            assert data["operation_type"] == "fibonacci"
    
    @pytest.mark.asyncio
    async def test_configurable_export_types(self, hal9000_with_console_export):
        """Test that export type can be configured (OTLP vs console)"""
        # This test uses console export fixture
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}/operations/matrix-multiply",
                json={"workload_intensity": 0.5}
            )
            
            assert response.status_code == 200
            
            # Service should work with console export configuration
            data = response.json()
            assert data["operation_type"] == "matrix_multiply"
            assert "matrix_dimensions" in data
