"""
Contract test for POST /operations/matrix-multiply endpoint
Tests the matrix multiplication API contract as defined in hal9000-api.openapi.yml
"""
import pytest
import httpx


class TestMatrixMultiplyContract:
    """Test matrix multiplication endpoint contract compliance"""
    
    BASE_URL = "http://localhost:8000"
    ENDPOINT = "/operations/matrix-multiply"
    
    @pytest.mark.asyncio
    async def test_matrix_multiply_valid_request_returns_200(self):
        """Test that valid matrix multiply request returns 200"""
        payload = {
            "workload_intensity": 0.8
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}{self.ENDPOINT}", 
                json=payload
            )
            assert response.status_code == 200
    
    @pytest.mark.asyncio
    async def test_matrix_multiply_response_schema(self):
        """Test that matrix multiply response matches OpenAPI schema"""
        payload = {
            "workload_intensity": 0.2
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}{self.ENDPOINT}", 
                json=payload
            )
            
            # Verify response is JSON
            assert "application/json" in response.headers["content-type"]
            
            # Verify response schema
            data = response.json()
            required_fields = [
                "operation_type", "matrix_dimensions", "result_summary",
                "execution_time_ms", "workload_intensity", "timestamp"
            ]
            
            for field in required_fields:
                assert field in data, f"Missing required field: {field}"
            
            assert data["operation_type"] == "matrix_multiply"
            
            # Verify matrix_dimensions structure
            assert "rows" in data["matrix_dimensions"]
            assert "cols" in data["matrix_dimensions"]
            assert isinstance(data["matrix_dimensions"]["rows"], int)
            assert isinstance(data["matrix_dimensions"]["cols"], int)
            assert data["matrix_dimensions"]["rows"] > 0
            assert data["matrix_dimensions"]["cols"] > 0
            
            # Verify result_summary structure
            result_summary = data["result_summary"]
            assert "checksum" in result_summary
            assert "max_value" in result_summary
            assert "min_value" in result_summary
            assert isinstance(result_summary["checksum"], (int, float))
            assert isinstance(result_summary["max_value"], (int, float))
            assert isinstance(result_summary["min_value"], (int, float))
            
            assert isinstance(data["execution_time_ms"], (int, float))
            assert data["workload_intensity"] == 0.2
    
    @pytest.mark.asyncio
    async def test_matrix_multiply_workload_intensity_affects_size(self):
        """Test that different workload intensities produce different matrix sizes"""
        # Test light workload
        light_payload = {"workload_intensity": 0.1}
        heavy_payload = {"workload_intensity": 1.0}
        
        async with httpx.AsyncClient() as client:
            light_response = await client.post(
                f"{self.BASE_URL}{self.ENDPOINT}", 
                json=light_payload
            )
            heavy_response = await client.post(
                f"{self.BASE_URL}{self.ENDPOINT}", 
                json=heavy_payload
            )
            
            if light_response.status_code == 200 and heavy_response.status_code == 200:
                light_data = light_response.json()
                heavy_data = heavy_response.json()
                
                light_size = light_data["matrix_dimensions"]["rows"]
                heavy_size = heavy_data["matrix_dimensions"]["rows"]
                
                # Heavy workload should produce larger matrices
                assert heavy_size >= light_size
    
    @pytest.mark.asyncio
    async def test_matrix_multiply_invalid_workload_intensity_returns_400(self):
        """Test that invalid workload_intensity returns 400"""
        payload = {
            "workload_intensity": 1.5  # Invalid: must be <= 1.0
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}{self.ENDPOINT}", 
                json=payload
            )
            assert response.status_code == 400
    
    @pytest.mark.asyncio
    async def test_matrix_multiply_default_workload_intensity(self):
        """Test that workload_intensity defaults to 0.5 when not provided"""
        payload = {}  # Empty payload should use default workload_intensity
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}{self.ENDPOINT}", 
                json=payload
            )
            
            if response.status_code == 200:
                data = response.json()
                assert data["workload_intensity"] == 0.5
    
    @pytest.mark.asyncio
    async def test_matrix_multiply_execution_time_recorded(self):
        """Test that execution time is properly recorded and reasonable"""
        payload = {
            "workload_intensity": 0.5
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}{self.ENDPOINT}", 
                json=payload
            )
            
            if response.status_code == 200:
                data = response.json()
                execution_time = data["execution_time_ms"]
                
                # Execution time should be positive and reasonable (< 30 seconds)
                assert execution_time > 0
                assert execution_time < 30000  # 30 seconds max for demo
