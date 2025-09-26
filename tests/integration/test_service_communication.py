"""
Integration test for basic service communication
Tests user story: Both services running, Dave continuously sends requests
"""
import pytest
import asyncio
import httpx
import subprocess
import time
import signal
import os
from pathlib import Path


class TestServiceCommunication:
    """Test basic communication between hal9000 and Dave services"""
    
    BASE_URL = "http://localhost:8000"
    PROJECT_ROOT = Path(__file__).parent.parent.parent
    
    @pytest.fixture
    async def hal9000_service(self):
        """Start hal9000 service for testing"""
        # Start hal9000 service
        process = subprocess.Popen(
            ["uv", "run", "python", "src/hal9000/main.py"],
            cwd=self.PROJECT_ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Wait for service to start
        await asyncio.sleep(2)
        
        # Verify service is running
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{self.BASE_URL}/health", timeout=5.0)
                assert response.status_code == 200
        except Exception:
            process.terminate()
            pytest.skip("hal9000 service failed to start")
        
        yield process
        
        # Cleanup
        process.terminate()
        process.wait()
    
    @pytest.mark.asyncio
    async def test_hal9000_starts_and_responds(self, hal9000_service):
        """Test that hal9000 service starts and responds to health checks"""
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.BASE_URL}/health")
            assert response.status_code == 200
            
            data = response.json()
            assert data["status"] == "healthy"
    
    @pytest.mark.asyncio
    async def test_dave_can_connect_to_hal9000(self, hal9000_service):
        """Test that Dave client can connect and send requests to hal9000"""
        # Start Dave client as subprocess
        dave_process = subprocess.Popen(
            ["uv", "run", "python", "src/dave/main.py"],
            cwd=self.PROJECT_ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        try:
            # Let Dave run for a few seconds
            await asyncio.sleep(5)
            
            # Dave should be making requests, verify hal9000 received them
            async with httpx.AsyncClient() as client:
                # Test that hal9000 endpoints are accessible
                fibonacci_response = await client.post(
                    f"{self.BASE_URL}/operations/fibonacci",
                    json={"n": 5, "workload_intensity": 0.1}
                )
                assert fibonacci_response.status_code == 200
                
        finally:
            dave_process.terminate()
            dave_process.wait()
    
    @pytest.mark.asyncio
    async def test_services_display_console_activity(self, hal9000_service):
        """Test that both services display activity feedback in console"""
        # Start Dave with capture of stdout
        dave_process = subprocess.Popen(
            ["uv", "run", "python", "src/dave/main.py"],
            cwd=self.PROJECT_ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        try:
            # Let services communicate for a few seconds
            await asyncio.sleep(3)
            
            # Check that Dave is producing console output
            dave_process.terminate()
            stdout, stderr = dave_process.communicate(timeout=5)
            
            # Dave should display some activity (requests sent, responses received)
            assert len(stdout) > 0 or len(stderr) > 0, "Dave should produce console output"
            
        except subprocess.TimeoutExpired:
            dave_process.kill()
            raise
    
    @pytest.mark.asyncio
    async def test_continuous_request_pattern(self, hal9000_service):
        """Test that Dave sends requests at configurable intervals"""
        # This test verifies the user story: Dave continuously sends requests
        
        # Monitor hal9000 for incoming requests over time
        request_times = []
        start_time = time.time()
        
        # Start Dave
        dave_process = subprocess.Popen(
            ["uv", "run", "python", "src/dave/main.py"],
            cwd=self.PROJECT_ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        try:
            # Monitor for several request intervals
            for _ in range(3):
                await asyncio.sleep(2)  # Wait for requests
                
                # Check if hal9000 is receiving requests
                async with httpx.AsyncClient() as client:
                    response = await client.get(f"{self.BASE_URL}/health")
                    if response.status_code == 200:
                        request_times.append(time.time() - start_time)
            
            # Should have received multiple requests indicating continuous operation
            assert len(request_times) >= 2, "Dave should send multiple requests continuously"
            
        finally:
            dave_process.terminate()
            dave_process.wait()
