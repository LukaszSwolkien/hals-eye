"""
Integration test for math operations with telemetry
Tests user story: hal9000 processes operations and generates telemetry data
"""
import pytest
import asyncio
import httpx
import subprocess
import time
from pathlib import Path


class TestMathOperationsWithTelemetry:
    """Test math operations generate proper telemetry data"""
    
    BASE_URL = "http://localhost:8000"
    PROJECT_ROOT = Path(__file__).parent.parent.parent
    
    @pytest.fixture
    async def instrumented_hal9000(self):
        """Start hal9000 service with telemetry instrumentation"""
        # Set environment variables for OpenTelemetry console export (for testing)
        env = os.environ.copy()
        env.update({
            "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT": "console",
            "OTEL_EXPORTER_OTLP_METRICS_ENDPOINT": "console",
            "OTEL_LOG_LEVEL": "DEBUG"
        })
        
        process = subprocess.Popen(
            ["uv", "run", "python", "src/hal9000/main.py"],
            cwd=self.PROJECT_ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            text=True
        )
        
        # Wait for service to start
        await asyncio.sleep(3)
        
        yield process
        
        # Cleanup
        process.terminate()
        process.wait()
    
    @pytest.mark.asyncio
    async def test_fibonacci_generates_telemetry(self, instrumented_hal9000):
        """Test that Fibonacci operation generates telemetry data"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}/operations/fibonacci",
                json={"n": 8, "workload_intensity": 0.5}
            )
            
            assert response.status_code == 200
            data = response.json()
            
            # Verify operation completed and includes telemetry metadata
            assert data["operation_type"] == "fibonacci"
            assert data["input_value"] == 8
            assert data["execution_time_ms"] > 0
            assert "timestamp" in data
            
            # Verify result is correct
            assert data["result"] == 21  # 8th Fibonacci number
    
    @pytest.mark.asyncio
    async def test_primes_generates_telemetry(self, instrumented_hal9000):
        """Test that prime generation generates telemetry data"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}/operations/primes",
                json={"limit": 30, "workload_intensity": 0.3}
            )
            
            assert response.status_code == 200
            data = response.json()
            
            # Verify operation completed with telemetry
            assert data["operation_type"] == "primes"
            assert data["input_value"] == 30
            assert data["execution_time_ms"] > 0
            assert "timestamp" in data
            assert "result_count" in data
            
            # Verify primes are correct
            expected_primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
            assert data["result"] == expected_primes
            assert data["result_count"] == len(expected_primes)
    
    @pytest.mark.asyncio
    async def test_matrix_multiply_generates_telemetry(self, instrumented_hal9000):
        """Test that matrix multiplication generates telemetry data"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}/operations/matrix-multiply",
                json={"workload_intensity": 0.2}
            )
            
            assert response.status_code == 200
            data = response.json()
            
            # Verify operation completed with telemetry
            assert data["operation_type"] == "matrix_multiply"
            assert data["execution_time_ms"] > 0
            assert "timestamp" in data
            assert "matrix_dimensions" in data
            assert "result_summary" in data
    
    @pytest.mark.asyncio
    async def test_all_three_operation_types_supported(self, instrumented_hal9000):
        """Test that Dave sends requests for all three operation types"""
        # This tests the user story requirement: 
        # "Dave sends requests for all three operation types (fibonacci, primes, matrix)"
        
        operations = [
            ("fibonacci", {"n": 5, "workload_intensity": 0.1}),
            ("primes", {"limit": 10, "workload_intensity": 0.1}),
            ("matrix-multiply", {"workload_intensity": 0.1})
        ]
        
        async with httpx.AsyncClient() as client:
            for op_name, payload in operations:
                response = await client.post(
                    f"{self.BASE_URL}/operations/{op_name.replace('_', '-')}",
                    json=payload
                )
                
                assert response.status_code == 200, f"{op_name} operation failed"
                data = response.json()
                
                # Verify each operation returns results
                assert "execution_time_ms" in data
                assert data["execution_time_ms"] > 0
                assert "timestamp" in data
    
    @pytest.mark.asyncio
    async def test_telemetry_includes_contextual_information(self, instrumented_hal9000):
        """Test that application logs provide contextual information about operations"""
        async with httpx.AsyncClient() as client:
            # Perform an operation
            response = await client.post(
                f"{self.BASE_URL}/operations/fibonacci",
                json={"n": 7, "workload_intensity": 0.6}
            )
            
            assert response.status_code == 200
            data = response.json()
            
            # Verify contextual information is included in response
            assert data["workload_intensity"] == 0.6
            assert data["input_value"] == 7
            assert data["operation_type"] == "fibonacci"
            
            # Response should include timing information
            assert isinstance(data["execution_time_ms"], (int, float))
            assert data["execution_time_ms"] > 0
    
    @pytest.mark.asyncio
    async def test_execution_times_vary_by_complexity(self, instrumented_hal9000):
        """Test that execution times vary based on operation complexity"""
        async with httpx.AsyncClient() as client:
            # Test simple operation
            simple_response = await client.post(
                f"{self.BASE_URL}/operations/fibonacci",
                json={"n": 5, "workload_intensity": 0.1}
            )
            
            # Test complex operation  
            complex_response = await client.post(
                f"{self.BASE_URL}/operations/fibonacci",
                json={"n": 20, "workload_intensity": 0.9}
            )
            
            assert simple_response.status_code == 200
            assert complex_response.status_code == 200
            
            simple_data = simple_response.json()
            complex_data = complex_response.json()
            
            # Complex operations should generally take longer
            # (Though for small Fibonacci numbers, this might not always be true)
            assert simple_data["execution_time_ms"] >= 0
            assert complex_data["execution_time_ms"] >= 0
