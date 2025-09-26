"""
Contract test for POST /operations/fibonacci endpoint
Tests the Fibonacci operation API contract as defined in hal9000-api.openapi.yml
"""
import pytest
import httpx


class TestFibonacciContract:
    """Test Fibonacci endpoint contract compliance"""
    
    BASE_URL = "http://localhost:8000"
    ENDPOINT = "/operations/fibonacci"
    
    @pytest.mark.asyncio
    async def test_fibonacci_valid_request_returns_200(self):
        """Test that valid Fibonacci request returns 200"""
        payload = {
            "n": 10,
            "workload_intensity": 0.5
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}{self.ENDPOINT}", 
                json=payload
            )
            assert response.status_code == 200
    
    @pytest.mark.asyncio
    async def test_fibonacci_response_schema(self):
        """Test that Fibonacci response matches OpenAPI schema"""
        payload = {
            "n": 10,
            "workload_intensity": 0.7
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
                "operation_type", "input_value", "result", 
                "execution_time_ms", "workload_intensity", "timestamp"
            ]
            
            for field in required_fields:
                assert field in data, f"Missing required field: {field}"
            
            assert data["operation_type"] == "fibonacci"
            assert data["input_value"] == 10
            assert isinstance(data["result"], int)
            assert data["result"] == 55  # 10th Fibonacci number
            assert isinstance(data["execution_time_ms"], (int, float))
            assert data["workload_intensity"] == 0.7
    
    @pytest.mark.asyncio
    async def test_fibonacci_invalid_n_returns_400(self):
        """Test that invalid n parameter returns 400"""
        payload = {
            "n": 0,  # Invalid: must be >= 1
            "workload_intensity": 0.5
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}{self.ENDPOINT}", 
                json=payload
            )
            assert response.status_code == 400
    
    @pytest.mark.asyncio
    async def test_fibonacci_invalid_workload_intensity_returns_400(self):
        """Test that invalid workload_intensity returns 400"""
        payload = {
            "n": 10,
            "workload_intensity": 1.5  # Invalid: must be <= 1.0
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}{self.ENDPOINT}", 
                json=payload
            )
            assert response.status_code == 400
    
    @pytest.mark.asyncio
    async def test_fibonacci_missing_n_returns_400(self):
        """Test that missing required n parameter returns 400"""
        payload = {
            "workload_intensity": 0.5
            # Missing required 'n' field
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}{self.ENDPOINT}", 
                json=payload
            )
            assert response.status_code == 400
