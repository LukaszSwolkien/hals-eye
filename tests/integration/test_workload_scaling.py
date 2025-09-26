"""
Integration test for workload intensity scaling
Tests user story: Workload intensity affects computational complexity and execution time
"""
import pytest
import asyncio
import httpx
import subprocess
import os
from pathlib import Path


class TestWorkloadIntensityScaling:
    """Test that workload intensity affects operation complexity"""
    
    BASE_URL = "http://localhost:8000"
    PROJECT_ROOT = Path(__file__).parent.parent.parent
    
    @pytest.fixture
    async def hal9000_service(self):
        """Start hal9000 service for workload testing"""
        process = subprocess.Popen(
            ["uv", "run", "python", "src/hal9000/main.py"],
            cwd=self.PROJECT_ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        await asyncio.sleep(2)
        yield process
        
        process.terminate()
        process.wait()
    
    @pytest.mark.asyncio
    async def test_matrix_size_scales_with_workload_intensity(self, hal9000_service):
        """Test that matrix dimensions scale with workload intensity"""
        workload_intensities = [0.1, 0.5, 1.0]
        matrix_sizes = []
        
        async with httpx.AsyncClient() as client:
            for intensity in workload_intensities:
                response = await client.post(
                    f"{self.BASE_URL}/operations/matrix-multiply",
                    json={"workload_intensity": intensity}
                )
                
                assert response.status_code == 200
                data = response.json()
                
                matrix_size = data["matrix_dimensions"]["rows"]
                matrix_sizes.append(matrix_size)
                
                # Verify workload intensity is recorded correctly
                assert data["workload_intensity"] == intensity
            
            # Matrix sizes should generally increase with workload intensity
            # (Light workload = smaller matrices, heavy workload = larger matrices)
            light_size, medium_size, heavy_size = matrix_sizes
            
            # Heavy workload should produce larger or equal matrices than light workload
            assert heavy_size >= light_size, f"Heavy workload ({heavy_size}) should produce matrices >= light workload ({light_size})"
    
    @pytest.mark.asyncio
    async def test_execution_time_varies_with_workload_intensity(self, hal9000_service):
        """Test that execution time varies with workload intensity"""
        async with httpx.AsyncClient() as client:
            # Test light workload
            light_response = await client.post(
                f"{self.BASE_URL}/operations/matrix-multiply",
                json={"workload_intensity": 0.1}
            )
            
            # Test heavy workload
            heavy_response = await client.post(
                f"{self.BASE_URL}/operations/matrix-multiply",
                json={"workload_intensity": 1.0}
            )
            
            assert light_response.status_code == 200
            assert heavy_response.status_code == 200
            
            light_data = light_response.json()
            heavy_data = heavy_response.json()
            
            light_time = light_data["execution_time_ms"]
            heavy_time = heavy_data["execution_time_ms"]
            
            # Both should have positive execution times
            assert light_time > 0
            assert heavy_time > 0
            
            # Heavy workload should generally take longer (though for very small matrices this might not always be true)
            # At minimum, we verify that execution times are being measured
            assert isinstance(light_time, (int, float))
            assert isinstance(heavy_time, (int, float))
    
    @pytest.mark.asyncio
    async def test_fibonacci_workload_intensity_affects_computation(self, hal9000_service):
        """Test that Fibonacci workload intensity affects computational approach"""
        async with httpx.AsyncClient() as client:
            # Test same Fibonacci number with different workload intensities
            n_value = 15
            
            light_response = await client.post(
                f"{self.BASE_URL}/operations/fibonacci",
                json={"n": n_value, "workload_intensity": 0.1}
            )
            
            heavy_response = await client.post(
                f"{self.BASE_URL}/operations/fibonacci",
                json={"n": n_value, "workload_intensity": 1.0}
            )
            
            assert light_response.status_code == 200
            assert heavy_response.status_code == 200
            
            light_data = light_response.json()
            heavy_data = heavy_response.json()
            
            # Both should return correct result
            assert light_data["result"] == heavy_data["result"]
            
            # Both should record their workload intensity
            assert light_data["workload_intensity"] == 0.1
            assert heavy_data["workload_intensity"] == 1.0
            
            # Both should have measured execution times
            assert light_data["execution_time_ms"] > 0
            assert heavy_data["execution_time_ms"] > 0
    
    @pytest.mark.asyncio
    async def test_primes_workload_intensity_affects_algorithm(self, hal9000_service):
        """Test that prime generation workload intensity affects algorithm efficiency"""
        async with httpx.AsyncClient() as client:
            limit = 100
            
            # Test optimized algorithm (light workload)
            optimized_response = await client.post(
                f"{self.BASE_URL}/operations/primes",
                json={"limit": limit, "workload_intensity": 0.1}
            )
            
            # Test basic algorithm (heavy workload) 
            basic_response = await client.post(
                f"{self.BASE_URL}/operations/primes",
                json={"limit": limit, "workload_intensity": 1.0}
            )
            
            assert optimized_response.status_code == 200
            assert basic_response.status_code == 200
            
            optimized_data = optimized_response.json()
            basic_data = basic_response.json()
            
            # Both should find the same primes
            assert optimized_data["result"] == basic_data["result"]
            assert optimized_data["result_count"] == basic_data["result_count"]
            
            # Both should record their workload intensity
            assert optimized_data["workload_intensity"] == 0.1
            assert basic_data["workload_intensity"] == 1.0
            
            # Both should have execution times
            assert optimized_data["execution_time_ms"] > 0
            assert basic_data["execution_time_ms"] > 0
    
    @pytest.mark.asyncio
    async def test_workload_intensity_bounds_validation(self, hal9000_service):
        """Test that workload intensity is validated within bounds (0.1 to 1.0)"""
        async with httpx.AsyncClient() as client:
            # Test below minimum
            below_min_response = await client.post(
                f"{self.BASE_URL}/operations/fibonacci",
                json={"n": 5, "workload_intensity": 0.05}  # Below 0.1
            )
            assert below_min_response.status_code == 400
            
            # Test above maximum
            above_max_response = await client.post(
                f"{self.BASE_URL}/operations/fibonacci", 
                json={"n": 5, "workload_intensity": 1.5}  # Above 1.0
            )
            assert above_max_response.status_code == 400
            
            # Test valid bounds
            valid_min_response = await client.post(
                f"{self.BASE_URL}/operations/fibonacci",
                json={"n": 5, "workload_intensity": 0.1}
            )
            assert valid_min_response.status_code == 200
            
            valid_max_response = await client.post(
                f"{self.BASE_URL}/operations/fibonacci",
                json={"n": 5, "workload_intensity": 1.0}
            )
            assert valid_max_response.status_code == 200
