"""
Contract test for POST /operations/primes endpoint
Tests the prime number generation API contract as defined in hal9000-api.openapi.yml
"""
import pytest
import httpx


class TestPrimesContract:
    """Test primes endpoint contract compliance"""
    
    BASE_URL = "http://localhost:8000"
    ENDPOINT = "/operations/primes"
    
    @pytest.mark.asyncio
    async def test_primes_valid_request_returns_200(self):
        """Test that valid primes request returns 200"""
        payload = {
            "limit": 20,
            "workload_intensity": 0.5
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}{self.ENDPOINT}", 
                json=payload
            )
            assert response.status_code == 200
    
    @pytest.mark.asyncio
    async def test_primes_response_schema(self):
        """Test that primes response matches OpenAPI schema"""
        payload = {
            "limit": 20,
            "workload_intensity": 0.3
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
                "operation_type", "input_value", "result", "result_count",
                "execution_time_ms", "workload_intensity", "timestamp"
            ]
            
            for field in required_fields:
                assert field in data, f"Missing required field: {field}"
            
            assert data["operation_type"] == "primes"
            assert data["input_value"] == 20
            assert isinstance(data["result"], list)
            assert all(isinstance(p, int) for p in data["result"])
            assert data["result"] == [2, 3, 5, 7, 11, 13, 17, 19]  # Primes up to 20
            assert data["result_count"] == len(data["result"])
            assert isinstance(data["execution_time_ms"], (int, float))
            assert data["workload_intensity"] == 0.3
    
    @pytest.mark.asyncio
    async def test_primes_invalid_limit_returns_400(self):
        """Test that invalid limit parameter returns 400"""
        payload = {
            "limit": 1,  # Invalid: must be >= 2
            "workload_intensity": 0.5
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}{self.ENDPOINT}", 
                json=payload
            )
            assert response.status_code == 400
    
    @pytest.mark.asyncio
    async def test_primes_limit_too_large_returns_400(self):
        """Test that limit exceeding maximum returns 400"""
        payload = {
            "limit": 20000,  # Invalid: must be <= 10000
            "workload_intensity": 0.5
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}{self.ENDPOINT}", 
                json=payload
            )
            assert response.status_code == 400
    
    @pytest.mark.asyncio
    async def test_primes_missing_limit_returns_400(self):
        """Test that missing required limit parameter returns 400"""
        payload = {
            "workload_intensity": 0.5
            # Missing required 'limit' field
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}{self.ENDPOINT}", 
                json=payload
            )
            assert response.status_code == 400
    
    @pytest.mark.asyncio
    async def test_primes_default_workload_intensity(self):
        """Test that workload_intensity defaults to 0.5 when not provided"""
        payload = {
            "limit": 10
            # workload_intensity should default to 0.5
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}{self.ENDPOINT}", 
                json=payload
            )
            
            if response.status_code == 200:
                data = response.json()
                assert data["workload_intensity"] == 0.5
