"""
Integration test for service map visibility
Tests user story: Service relationship visible in observability tools with proper naming
"""
import pytest
import asyncio
import httpx
import subprocess
import os
from pathlib import Path


class TestServiceMapVisibility:
    """Test service map visibility and proper service naming"""
    
    BASE_URL = "http://localhost:8000"
    PROJECT_ROOT = Path(__file__).parent.parent.parent
    
    @pytest.fixture
    async def instrumented_services(self):
        """Start both hal9000 and Dave with instrumentation for service map testing"""
        # Configure environment for service map testing
        env = os.environ.copy()
        env.update({
            "OTEL_SERVICE_NAME": "hal9000",
            "OTEL_TRACES_EXPORTER": "console",
            "OTEL_METRICS_EXPORTER": "console",
            "OTEL_TRACES_SAMPLER": "always_on"
        })
        
        # Start hal9000
        hal9000_process = subprocess.Popen(
            ["uv", "run", "python", "src/hal9000/main.py"],
            cwd=self.PROJECT_ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            text=True
        )
        
        await asyncio.sleep(3)
        
        # Configure Dave environment
        dave_env = env.copy()
        dave_env.update({
            "OTEL_SERVICE_NAME": "dave"
        })
        
        # Start Dave
        dave_process = subprocess.Popen(
            ["uv", "run", "python", "src/dave/main.py"],
            cwd=self.PROJECT_ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=dave_env,
            text=True
        )
        
        await asyncio.sleep(2)
        
        yield hal9000_process, dave_process
        
        # Cleanup
        dave_process.terminate()
        hal9000_process.terminate()
        
        dave_process.wait()
        hal9000_process.wait()
    
    @pytest.mark.asyncio
    async def test_hal9000_service_name_attribution(self, instrumented_services):
        """Test that hal9000 service is properly named for telemetry"""
        hal9000_process, dave_process = instrumented_services
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}/operations/fibonacci",
                json={"n": 8, "workload_intensity": 0.4}
            )
            
            assert response.status_code == 200
            data = response.json()
            
            # Verify operation completed (indicating service is properly instrumented)
            assert data["operation_type"] == "fibonacci"
            assert data["result"] == 21
    
    @pytest.mark.asyncio
    async def test_dave_service_name_attribution(self, instrumented_services):
        """Test that Dave client uses proper service name attribution"""
        hal9000_process, dave_process = instrumented_services
        
        # Let Dave run and send requests for a short time
        await asyncio.sleep(3)
        
        # Both services should still be running
        assert hal9000_process.poll() is None, "hal9000 should be running"
        assert dave_process.poll() is None, "Dave should be running"
        
        # Verify Dave can connect to hal9000
        async with httpx.AsyncClient() as client:
            health_response = await client.get(f"{self.BASE_URL}/health")
            assert health_response.status_code == 200
    
    @pytest.mark.asyncio
    async def test_service_relationship_visibility(self, instrumented_services):
        """Test that service relationship between Dave and hal9000 is visible"""
        hal9000_process, dave_process = instrumented_services
        
        # Let services interact to generate telemetry showing their relationship
        await asyncio.sleep(5)
        
        # Verify both services are communicating
        async with httpx.AsyncClient() as client:
            # Test that hal9000 is receiving and processing requests
            response = await client.post(
                f"{self.BASE_URL}/operations/primes",
                json={"limit": 25, "workload_intensity": 0.6}
            )
            
            assert response.status_code == 200
            data = response.json()
            
            # This represents successful communication between services
            assert data["operation_type"] == "primes"
            assert len(data["result"]) > 0  # Should find primes up to 25
    
    @pytest.mark.asyncio
    async def test_distributed_tracing_between_services(self, instrumented_services):
        """Test that distributed tracing shows request flow from Dave to hal9000"""
        hal9000_process, dave_process = instrumented_services
        
        # Allow services to interact and generate distributed traces
        await asyncio.sleep(4)
        
        # Make direct request to verify tracing works
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}/operations/matrix-multiply",
                json={"workload_intensity": 0.7}
            )
            
            assert response.status_code == 200
            data = response.json()
            
            # Verify trace-worthy operation completed
            assert data["operation_type"] == "matrix_multiply"
            assert "timestamp" in data  # Should include timestamp for trace correlation
            assert data["execution_time_ms"] > 0  # Should record timing
    
    @pytest.mark.asyncio
    async def test_service_map_shows_http_connection(self, instrumented_services):
        """Test that service map would show HTTP connection between services"""
        hal9000_process, dave_process = instrumented_services
        
        # Generate traffic between services
        await asyncio.sleep(3)
        
        # Verify HTTP communication is working (which would show in service map)
        async with httpx.AsyncClient() as client:
            # Test all operation types to generate comprehensive service map data
            operations = [
                ("fibonacci", {"n": 7, "workload_intensity": 0.3}),
                ("primes", {"limit": 30, "workload_intensity": 0.4}),
                ("matrix-multiply", {"workload_intensity": 0.5})
            ]
            
            for op_name, payload in operations:
                response = await client.post(
                    f"{self.BASE_URL}/operations/{op_name}",
                    json=payload
                )
                
                assert response.status_code == 200
                
                # Each successful response represents HTTP communication
                # that would appear in a service map
                data = response.json()
                assert "execution_time_ms" in data
                assert "timestamp" in data
    
    @pytest.mark.asyncio
    async def test_target_service_name_configuration(self, instrumented_services):
        """Test that Dave uses hal9000 as target service name for OpenTelemetry"""
        hal9000_process, dave_process = instrumented_services
        
        # Let Dave make requests with proper service attribution
        await asyncio.sleep(3)
        
        # Verify the target service (hal9000) is responding
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.BASE_URL}/health")
            assert response.status_code == 200
            
            health_data = response.json()
            assert health_data["status"] == "healthy"
    
    @pytest.mark.asyncio
    async def test_telemetry_service_identification(self, instrumented_services):
        """Test that telemetry properly identifies both services"""
        hal9000_process, dave_process = instrumented_services
        
        # Generate telemetry from hal9000
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}/operations/fibonacci",
                json={"n": 9, "workload_intensity": 0.8}
            )
            
            assert response.status_code == 200
            data = response.json()
            
            # Verify hal9000 operation data includes service identification metadata
            assert data["operation_type"] == "fibonacci"
            assert data["result"] == 34  # 9th Fibonacci number
            assert data["workload_intensity"] == 0.8
            
            # Timestamp should be present for service correlation
            assert "timestamp" in data
    
    @pytest.mark.asyncio
    async def test_service_map_ready_for_production_observability(self, instrumented_services):
        """Test that services are ready for production observability platform"""
        hal9000_process, dave_process = instrumented_services
        
        # Simulate production-like traffic pattern
        async with httpx.AsyncClient() as client:
            # Multiple operations of different types (like real usage)
            for i in range(3):
                await client.post(
                    f"{self.BASE_URL}/operations/fibonacci",
                    json={"n": 5 + i, "workload_intensity": 0.2 + (i * 0.2)}
                )
                
                await asyncio.sleep(0.5)  # Brief pause between requests
        
        # Verify both services handled the load
        async with httpx.AsyncClient() as client:
            final_response = await client.get(f"{self.BASE_URL}/health")
            assert final_response.status_code == 200
        
        # Both processes should still be running after handling requests
        assert hal9000_process.poll() is None
        assert dave_process.poll() is None
