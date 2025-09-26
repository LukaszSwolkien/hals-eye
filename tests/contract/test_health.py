"""
Contract test for GET /health endpoint
Tests the health check API contract as defined in hal9000-api.openapi.yml
"""
import pytest
import httpx


class TestHealthContract:
    """Test health endpoint contract compliance"""
    
    BASE_URL = "http://localhost:8000"
    
    @pytest.mark.asyncio
    async def test_health_endpoint_returns_200(self):
        """Test that GET /health returns 200 status code"""
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.BASE_URL}/health")
            assert response.status_code == 200
    
    @pytest.mark.asyncio
    async def test_health_endpoint_response_schema(self):
        """Test that GET /health returns correct JSON schema"""
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.BASE_URL}/health")
            
            # Verify response is JSON
            assert response.headers["content-type"] == "application/json"
            
            # Verify response schema matches OpenAPI spec
            data = response.json()
            assert "status" in data
            assert "timestamp" in data
            assert data["status"] == "healthy"
            assert isinstance(data["timestamp"], str)
            
            # Verify timestamp is ISO 8601 format
            from datetime import datetime
            datetime.fromisoformat(data["timestamp"].replace("Z", "+00:00"))
    
    @pytest.mark.asyncio 
    async def test_health_endpoint_content_type(self):
        """Test that GET /health returns correct content type"""
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.BASE_URL}/health")
            assert "application/json" in response.headers["content-type"]
