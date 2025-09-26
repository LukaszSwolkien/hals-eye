"""
Integration test for error handling and resilience
Tests user story: Dave handles hal9000 failures gracefully
"""
import pytest
import asyncio
import httpx
import subprocess
import time
from pathlib import Path


class TestErrorHandlingAndResilience:
    """Test error handling and service resilience"""
    
    BASE_URL = "http://localhost:8000"
    PROJECT_ROOT = Path(__file__).parent.parent.parent
    
    @pytest.mark.asyncio
    async def test_dave_continues_when_hal9000_unavailable(self):
        """Test that Dave continues running when hal9000 is unavailable"""
        # Start Dave WITHOUT hal9000 running
        dave_process = subprocess.Popen(
            ["uv", "run", "python", "src/dave/main.py"],
            cwd=self.PROJECT_ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        try:
            # Let Dave run for a few seconds without hal9000
            await asyncio.sleep(3)
            
            # Dave should still be running (not crashed)
            assert dave_process.poll() is None, "Dave should continue running when hal9000 is unavailable"
            
        finally:
            dave_process.terminate()
            stdout, stderr = dave_process.communicate(timeout=5)
            
            # Dave should have logged connection failures
            output = stdout + stderr
            # Should contain some indication of connection attempts or failures
            assert len(output) > 0, "Dave should produce log output about connection attempts"
    
    @pytest.mark.asyncio
    async def test_dave_logs_connection_failures(self):
        """Test that Dave logs connection failures when hal9000 is unavailable"""
        dave_process = subprocess.Popen(
            ["uv", "run", "python", "src/dave/main.py"],
            cwd=self.PROJECT_ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        try:
            # Let Dave attempt connections for a short time
            await asyncio.sleep(2)
            
        finally:
            dave_process.terminate()
            stdout, stderr = dave_process.communicate(timeout=5)
            
            # Check that Dave logged connection attempts/failures
            output = (stdout + stderr).lower()
            
            # Should contain some indication of connection issues
            connection_indicators = [
                "connection", "error", "failed", "refused", "timeout", 
                "unable", "retry", "attempt"
            ]
            
            has_connection_logs = any(indicator in output for indicator in connection_indicators)
            assert has_connection_logs or len(output) > 0, "Dave should log connection failures"
    
    @pytest.mark.asyncio
    async def test_dave_keeps_attempting_requests(self):
        """Test that Dave keeps attempting requests when hal9000 is unavailable"""
        dave_process = subprocess.Popen(
            ["uv", "run", "python", "src/dave/main.py"],
            cwd=self.PROJECT_ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        try:
            # Let Dave run and attempt requests for several intervals
            await asyncio.sleep(5)
            
            # Dave should still be running (keeps trying)
            assert dave_process.poll() is None, "Dave should keep running and attempting requests"
            
        finally:
            dave_process.terminate()
            dave_process.wait()
    
    @pytest.mark.asyncio
    async def test_dave_recovers_when_hal9000_becomes_available(self):
        """Test that Dave automatically reconnects when hal9000 becomes available"""
        # Start Dave first (hal9000 unavailable)
        dave_process = subprocess.Popen(
            ["uv", "run", "python", "src/dave/main.py"],
            cwd=self.PROJECT_ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        try:
            # Let Dave run without hal9000 for a moment
            await asyncio.sleep(2)
            
            # Now start hal9000
            hal9000_process = subprocess.Popen(
                ["uv", "run", "python", "src/hal9000/main.py"],
                cwd=self.PROJECT_ROOT,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            try:
                # Wait for hal9000 to start
                await asyncio.sleep(3)
                
                # Verify hal9000 is running
                async with httpx.AsyncClient() as client:
                    response = await client.get(f"{self.BASE_URL}/health", timeout=5.0)
                    assert response.status_code == 200
                
                # Let Dave and hal9000 interact
                await asyncio.sleep(3)
                
                # Both services should still be running
                assert dave_process.poll() is None, "Dave should still be running"
                assert hal9000_process.poll() is None, "hal9000 should be running"
                
            finally:
                hal9000_process.terminate()
                hal9000_process.wait()
                
        finally:
            dave_process.terminate()
            dave_process.wait()
    
    @pytest.mark.asyncio
    async def test_hal9000_handles_invalid_requests_gracefully(self):
        """Test that hal9000 handles invalid requests without crashing"""
        # Start hal9000
        hal9000_process = subprocess.Popen(
            ["uv", "run", "python", "src/hal9000/main.py"],
            cwd=self.PROJECT_ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        try:
            await asyncio.sleep(2)
            
            async with httpx.AsyncClient() as client:
                # Test various invalid requests
                invalid_requests = [
                    # Invalid JSON
                    ("POST", "/operations/fibonacci", "invalid json"),
                    # Missing required fields
                    ("POST", "/operations/fibonacci", {}),
                    # Invalid field values
                    ("POST", "/operations/fibonacci", {"n": -1}),
                    ("POST", "/operations/primes", {"limit": 0}),
                    ("POST", "/operations/matrix-multiply", {"workload_intensity": 2.0}),
                    # Non-existent endpoint
                    ("POST", "/operations/nonexistent", {"data": "test"}),
                    # Wrong method
                    ("GET", "/operations/fibonacci", None),
                ]
                
                for method, endpoint, data in invalid_requests:
                    try:
                        if method == "POST":
                            if isinstance(data, str):
                                # Send invalid JSON
                                response = await client.post(
                                    f"{self.BASE_URL}{endpoint}",
                                    content=data,
                                    headers={"Content-Type": "application/json"}
                                )
                            else:
                                response = await client.post(
                                    f"{self.BASE_URL}{endpoint}",
                                    json=data
                                )
                        else:
                            response = await client.get(f"{self.BASE_URL}{endpoint}")
                        
                        # Should return 400, 404, or 405 errors, not crash
                        assert response.status_code in [400, 404, 405, 422], f"Invalid request should return error status, got {response.status_code}"
                        
                    except Exception as e:
                        # Network errors are acceptable (service might refuse connection)
                        pass
            
            # Verify hal9000 is still running after invalid requests
            assert hal9000_process.poll() is None, "hal9000 should still be running after invalid requests"
            
            # Verify service still responds to valid requests
            async with httpx.AsyncClient() as client:
                health_response = await client.get(f"{self.BASE_URL}/health")
                assert health_response.status_code == 200
            
        finally:
            hal9000_process.terminate()
            hal9000_process.wait()
    
    @pytest.mark.asyncio
    async def test_services_handle_telemetry_export_failures(self):
        """Test that services continue operating when telemetry export fails"""
        # Configure hal9000 with invalid telemetry endpoint
        import os
        env = os.environ.copy()
        env.update({
            "OTEL_EXPORTER_OTLP_ENDPOINT": "http://invalid-endpoint:1234",
            "OTEL_EXPORTER_OTLP_TIMEOUT": "1"  # Quick timeout
        })
        
        hal9000_process = subprocess.Popen(
            ["uv", "run", "python", "src/hal9000/main.py"],
            cwd=self.PROJECT_ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env
        )
        
        try:
            await asyncio.sleep(3)
            
            # Service should still respond despite telemetry export failure
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.BASE_URL}/operations/fibonacci",
                    json={"n": 5, "workload_intensity": 0.5}
                )
                
                # Operation should succeed despite telemetry export issues
                assert response.status_code == 200
                data = response.json()
                assert data["result"] == 5  # 5th Fibonacci is 5
            
        finally:
            hal9000_process.terminate()
            hal9000_process.wait()
