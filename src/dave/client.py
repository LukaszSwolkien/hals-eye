"""
HTTP client for Dave service
Sends requests to hal9000 and collects telemetry data
"""
import asyncio
import random
import time
from typing import Dict, Any, Optional, List
from datetime import datetime, timezone
import httpx
from opentelemetry import trace

import sys
import os
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.shared.config import get_config
from src.shared.telemetry import get_dave_tracer, get_dave_meter
from src.shared.logging_config import get_logger, log_operation_start, log_operation_complete, log_operation_error


class Hal9000Client:
    """HTTP client for communicating with hal9000 service"""
    
    def __init__(self):
        """Initialize the hal9000 client"""
        self.config = get_config()
        self.dave_config = self.config.get_dave_config()
        self.base_url = self.dave_config["endpoint"]
        self.target_service_name = self.dave_config["target_service_name"]
        self.request_interval = self.dave_config["request_interval"]
        
        self.logger = get_logger("dave", "dave.client")
        self.tracer = get_dave_tracer()
        self.meter = get_dave_meter()
        
        # Create metrics instruments
        self.request_counter = self.meter.create_counter(
            "dave_requests_total",
            description="Total number of requests sent to hal9000"
        )
        
        self.request_duration = self.meter.create_histogram(
            "dave_request_duration_ms",
            description="Request duration in milliseconds"
        )
        
        self.error_counter = self.meter.create_counter(
            "dave_errors_total",
            description="Total number of errors encountered"
        )
        
        # HTTP client configuration
        self.timeout = httpx.Timeout(30.0)  # 30 second timeout
        self.client: Optional[httpx.AsyncClient] = None
    
    async def __aenter__(self):
        """Async context manager entry"""
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=self.timeout,
            headers={"User-Agent": f"Dave-Client/1.0.0 (target:{self.target_service_name})"}
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.client:
            await self.client.aclose()
    
    async def health_check(self) -> Dict[str, Any]:
        """Check hal9000 service health"""
        with self.tracer.start_as_current_span("health_check_request") as span:
            span.set_attribute("target.service", self.target_service_name)
            span.set_attribute("request.type", "health_check")
            
            
            start_time = time.time()
            
            try:
                self.logger.info("Checking hal9000 health", target_service=self.target_service_name)
                
                response = await self.client.get("/health")
                execution_time = (time.time() - start_time) * 1000
                
                # Record metrics
                self.request_counter.add(1, {"operation_type": "health", "status": "success"})
                self.request_duration.record(execution_time, {"operation_type": "health"})
                
                span.set_attribute("response.status_code", response.status_code)
                span.set_attribute("request.duration_ms", execution_time)
                
                if response.status_code == 200:
                    data = response.json()
                    self.logger.info("Health check successful", 
                                   target_service=self.target_service_name,
                                   duration_ms=execution_time)
                    return {"success": True, "data": data, "duration_ms": execution_time}
                else:
                    self.logger.warning("Health check failed", 
                                      target_service=self.target_service_name,
                                      status_code=response.status_code)
                    return {"success": False, "status_code": response.status_code, "duration_ms": execution_time}
                    
            except Exception as e:
                execution_time = (time.time() - start_time) * 1000
                self.error_counter.add(1, {"operation_type": "health", "error_type": type(e).__name__})
                
                span.record_exception(e)
                span.set_status(trace.Status(trace.StatusCode.ERROR, str(e)))
                
                self.logger.error("Health check error", 
                                target_service=self.target_service_name,
                                error=str(e),
                                duration_ms=execution_time)
                return {"success": False, "error": str(e), "duration_ms": execution_time}
    
    async def fibonacci_request(self, n: int, workload_intensity: float) -> Dict[str, Any]:
        """Request Fibonacci calculation from hal9000"""
        with self.tracer.start_as_current_span("fibonacci_request") as span:
            span.set_attribute("target.service", self.target_service_name)
            span.set_attribute("request.type", "fibonacci")
            span.set_attribute("fibonacci.n", n)
            span.set_attribute("workload_intensity", workload_intensity)
            
            start_time = time.time()
            
            try:
                payload = {"n": n, "workload_intensity": workload_intensity}
                
                self.logger.info("Requesting Fibonacci calculation", 
                               target_service=self.target_service_name,
                               n=n,
                               workload_intensity=workload_intensity)
                
                response = await self.client.post("/operations/fibonacci", json=payload)
                execution_time = (time.time() - start_time) * 1000
                
                # Record metrics
                status = "success" if response.status_code == 200 else "error"
                self.request_counter.add(1, {"operation_type": "fibonacci", "status": status})
                self.request_duration.record(execution_time, {"operation_type": "fibonacci"})
                
                span.set_attribute("response.status_code", response.status_code)
                span.set_attribute("request.duration_ms", execution_time)
                
                if response.status_code == 200:
                    data = response.json()
                    self.logger.info("Fibonacci request successful", 
                                   target_service=self.target_service_name,
                                   n=n,
                                   result=data.get("result"),
                                   duration_ms=execution_time)
                    return {"success": True, "data": data, "duration_ms": execution_time}
                else:
                    self.logger.warning("Fibonacci request failed", 
                                      target_service=self.target_service_name,
                                      n=n,
                                      status_code=response.status_code)
                    return {"success": False, "status_code": response.status_code, "duration_ms": execution_time}
                    
            except Exception as e:
                execution_time = (time.time() - start_time) * 1000
                self.error_counter.add(1, {"operation_type": "fibonacci", "error_type": type(e).__name__})
                
                span.record_exception(e)
                span.set_status(trace.Status(trace.StatusCode.ERROR, str(e)))
                
                self.logger.error("Fibonacci request error", 
                                target_service=self.target_service_name,
                                n=n,
                                error=str(e),
                                duration_ms=execution_time)
                return {"success": False, "error": str(e), "duration_ms": execution_time}
    
    async def primes_request(self, limit: int, workload_intensity: float) -> Dict[str, Any]:
        """Request prime generation from hal9000"""
        with self.tracer.start_as_current_span("primes_request") as span:
            span.set_attribute("target.service", self.target_service_name)
            span.set_attribute("request.type", "primes")
            span.set_attribute("primes.limit", limit)
            span.set_attribute("workload_intensity", workload_intensity)
            
            start_time = time.time()
            
            try:
                payload = {"limit": limit, "workload_intensity": workload_intensity}
                
                self.logger.info("Requesting prime generation", 
                               target_service=self.target_service_name,
                               limit=limit,
                               workload_intensity=workload_intensity)
                
                response = await self.client.post("/operations/primes", json=payload)
                execution_time = (time.time() - start_time) * 1000
                
                # Record metrics
                status = "success" if response.status_code == 200 else "error"
                self.request_counter.add(1, {"operation_type": "primes", "status": status})
                self.request_duration.record(execution_time, {"operation_type": "primes"})
                
                span.set_attribute("response.status_code", response.status_code)
                span.set_attribute("request.duration_ms", execution_time)
                
                if response.status_code == 200:
                    data = response.json()
                    self.logger.info("Primes request successful", 
                                   target_service=self.target_service_name,
                                   limit=limit,
                                   result_count=data.get("result_count"),
                                   duration_ms=execution_time)
                    return {"success": True, "data": data, "duration_ms": execution_time}
                else:
                    self.logger.warning("Primes request failed", 
                                      target_service=self.target_service_name,
                                      limit=limit,
                                      status_code=response.status_code)
                    return {"success": False, "status_code": response.status_code, "duration_ms": execution_time}
                    
            except Exception as e:
                execution_time = (time.time() - start_time) * 1000
                self.error_counter.add(1, {"operation_type": "primes", "error_type": type(e).__name__})
                
                span.record_exception(e)
                span.set_status(trace.Status(trace.StatusCode.ERROR, str(e)))
                
                self.logger.error("Primes request error", 
                                target_service=self.target_service_name,
                                limit=limit,
                                error=str(e),
                                duration_ms=execution_time)
                return {"success": False, "error": str(e), "duration_ms": execution_time}
    
    async def matrix_multiply_request(self, workload_intensity: float) -> Dict[str, Any]:
        """Request matrix multiplication from hal9000"""
        with self.tracer.start_as_current_span("matrix_multiply_request") as span:
            span.set_attribute("target.service", self.target_service_name)
            span.set_attribute("request.type", "matrix_multiply")
            span.set_attribute("workload_intensity", workload_intensity)
            
            start_time = time.time()
            
            try:
                payload = {"workload_intensity": workload_intensity}
                
                self.logger.info("Requesting matrix multiplication", 
                               target_service=self.target_service_name,
                               workload_intensity=workload_intensity)
                
                response = await self.client.post("/operations/matrix-multiply", json=payload)
                execution_time = (time.time() - start_time) * 1000
                
                # Record metrics
                status = "success" if response.status_code == 200 else "error"
                self.request_counter.add(1, {"operation_type": "matrix_multiply", "status": status})
                self.request_duration.record(execution_time, {"operation_type": "matrix_multiply"})
                
                span.set_attribute("response.status_code", response.status_code)
                span.set_attribute("request.duration_ms", execution_time)
                
                if response.status_code == 200:
                    data = response.json()
                    dimensions = data.get("matrix_dimensions", {})
                    self.logger.info("Matrix multiply request successful", 
                                   target_service=self.target_service_name,
                                   matrix_dimensions=dimensions,
                                   duration_ms=execution_time)
                    return {"success": True, "data": data, "duration_ms": execution_time}
                else:
                    self.logger.warning("Matrix multiply request failed", 
                                      target_service=self.target_service_name,
                                      status_code=response.status_code)
                    return {"success": False, "status_code": response.status_code, "duration_ms": execution_time}
                    
            except Exception as e:
                execution_time = (time.time() - start_time) * 1000
                self.error_counter.add(1, {"operation_type": "matrix_multiply", "error_type": type(e).__name__})
                
                span.record_exception(e)
                span.set_status(trace.Status(trace.StatusCode.ERROR, str(e)))
                
                self.logger.error("Matrix multiply request error", 
                                target_service=self.target_service_name,
                                error=str(e),
                                duration_ms=execution_time)
                return {"success": False, "error": str(e), "duration_ms": execution_time}
    
    async def random_operation_request(self) -> Dict[str, Any]:
        """Send a random operation request to hal9000"""
        # Randomly choose an operation type
        operations = ["fibonacci", "primes", "matrix_multiply"]
        operation_type = random.choice(operations)
        
        # Generate random parameters based on operation type
        if operation_type == "fibonacci":
            n = random.randint(5, 20)  # Reasonable range for demo
            workload_intensity = random.uniform(0.1, 1.0)
            return await self.fibonacci_request(n, workload_intensity)
            
        elif operation_type == "primes":
            limit = random.randint(20, 200)  # Reasonable range for demo
            workload_intensity = random.uniform(0.1, 1.0)
            return await self.primes_request(limit, workload_intensity)
            
        else:  # matrix_multiply
            workload_intensity = random.uniform(0.1, 1.0)
            return await self.matrix_multiply_request(workload_intensity)
