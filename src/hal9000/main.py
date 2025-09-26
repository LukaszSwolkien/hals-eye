"""
hal9000 Flask service
Provides mathematical operations with OpenTelemetry instrumentation
"""
import time
import sys
from datetime import datetime, timezone
from typing import Dict, Any
from pathlib import Path

from flask import Flask, request, jsonify

# Add the project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.shared.config import get_config
from src.shared.telemetry import setup_hal9000_telemetry, get_hal9000_tracer, get_hal9000_meter
from src.shared.logging_config import setup_logging, get_logger, log_operation_start, log_operation_complete, log_operation_error
from src.hal9000.operations import calculate_fibonacci, generate_primes, multiply_random_matrices


# Global variables
config = get_config()
logger = get_logger("hal9000", "hal9000.main")
tracer = None
meter = None
operation_counter = None
operation_duration = None
operation_type_histogram = None
telemetry_manager = None


def validate_workload_intensity(workload_intensity: Any) -> float:
    """Validate workload intensity value"""
    if not isinstance(workload_intensity, (int, float)) or workload_intensity < 0.1 or workload_intensity > 1.0:
        raise ValueError("workload_intensity must be a number between 0.1 and 1.0")
    return float(workload_intensity)


def validate_fibonacci_request(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate Fibonacci request data"""
    if not data or 'n' not in data:
        raise ValueError("Missing required field: n")
    
    n = data['n']
    if not isinstance(n, int) or n < 1 or n > 100:
        raise ValueError("n must be an integer between 1 and 100")
    
    workload_intensity = validate_workload_intensity(data.get('workload_intensity', 0.5))
    return {'n': n, 'workload_intensity': workload_intensity}


def validate_primes_request(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate primes request data"""
    if not data or 'limit' not in data:
        raise ValueError("Missing required field: limit")
    
    limit = data['limit']
    if not isinstance(limit, int) or limit < 2 or limit > 10000:
        raise ValueError("limit must be an integer between 2 and 10000")
    
    workload_intensity = validate_workload_intensity(data.get('workload_intensity', 0.5))
    return {'limit': limit, 'workload_intensity': workload_intensity}


def validate_matrix_request(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate matrix request data"""
    data = data or {}
    workload_intensity = validate_workload_intensity(data.get('workload_intensity', 0.5))
    return {'workload_intensity': workload_intensity}


def create_app():
    """Create and configure Flask application"""
    app = Flask(__name__)
    
    # Instrument Flask app for OpenTelemetry AFTER creation
    global telemetry_manager
    if telemetry_manager:
        telemetry_manager.instrument_flask_app(app)
    
    @app.before_request
    def log_request():
        """Log incoming requests"""
        logger.info(
            f"Incoming request: {request.method} {request.path}",
            method=request.method,
            path=request.path,
            query_params=str(request.args)
        )
    
    @app.after_request
    def log_response(response):
        """Log outgoing responses"""
        logger.info(
            f"Request completed: {response.status_code}",
            method=request.method,
            path=request.path,
            status_code=response.status_code,
            execution_time_ms=getattr(request, 'execution_time', 0)
        )
        return response
    
    @app.errorhandler(400)
    def handle_bad_request(e):
        return jsonify({"error": str(e.description)}), 400
    
    @app.errorhandler(500)
    def handle_internal_error(e):
        return jsonify({"error": "Internal server error"}), 500
    
    @app.route('/health', methods=['GET'])
    def health_check():
        """Health check endpoint - returns service health status"""
        logger.info("Health check requested")
        
        response = {
            "status": "healthy",
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        logger.info("Health check completed", status="healthy")
        return jsonify(response)
    
    @app.route('/operations/fibonacci', methods=['POST'])
    def fibonacci_operation():
        """Calculate nth Fibonacci number with configurable workload intensity"""
        start_time = time.time()
        
        try:
            # Parse and validate request data
            data = request.get_json() or {}
            validated = validate_fibonacci_request(data)
            n = validated['n']
            workload_intensity = validated['workload_intensity']
            
            log_operation_start(logger, "fibonacci", n=n, workload_intensity=workload_intensity)
            
            # Perform Fibonacci calculation
            result = calculate_fibonacci(n, workload_intensity)
            execution_time = (time.time() - start_time) * 1000
            
            # Record metrics
            operation_counter.add(1, {"operation_type": "fibonacci"})
            operation_duration.record(execution_time, {"operation_type": "fibonacci"})
            operation_type_histogram.record(1, {"operation_type": "fibonacci"})
            
            response = {
                "operation_type": "fibonacci",
                "input_value": n,
                "result": result,
                "execution_time_ms": execution_time,
                "workload_intensity": workload_intensity,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
            log_operation_complete(logger, "fibonacci", execution_time, n=n, result=result, workload_intensity=workload_intensity)
            print(f"✓ Fibonacci({n}) = {result} (intensity: {workload_intensity}, {execution_time:.2f}ms)")
            
            return jsonify(response)
            
        except (ValueError, TypeError) as e:
            return jsonify({"error": str(e)}), 400
        except Exception as e:
            log_operation_error(logger, "fibonacci", e, n=n, workload_intensity=workload_intensity)
            return jsonify({"error": str(e)}), 500
    
    @app.route('/operations/primes', methods=['POST'])
    def primes_operation():
        """Generate prime numbers up to limit with configurable algorithm efficiency"""
        start_time = time.time()
        
        try:
            # Parse and validate request data
            data = request.get_json() or {}
            validated = validate_primes_request(data)
            limit = validated['limit']
            workload_intensity = validated['workload_intensity']
            
            log_operation_start(logger, "primes", limit=limit, workload_intensity=workload_intensity)
            
            # Perform prime generation
            result = generate_primes(limit, workload_intensity)
            execution_time = (time.time() - start_time) * 1000
            
            # Record metrics
            operation_counter.add(1, {"operation_type": "primes"})
            operation_duration.record(execution_time, {"operation_type": "primes"})
            operation_type_histogram.record(1, {"operation_type": "primes"})
            
            response = {
                "operation_type": "primes",
                "input_value": limit,
                "result": result,
                "result_count": len(result),
                "execution_time_ms": execution_time,
                "workload_intensity": workload_intensity,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
            log_operation_complete(logger, "primes", execution_time, limit=limit, result_count=len(result), workload_intensity=workload_intensity)
            print(f"✓ Primes up to {limit}: {len(result)} found (intensity: {workload_intensity}, {execution_time:.2f}ms)")
            
            return jsonify(response)
            
        except (ValueError, TypeError) as e:
            return jsonify({"error": str(e)}), 400
        except Exception as e:
            log_operation_error(logger, "primes", e, limit=limit, workload_intensity=workload_intensity)
            return jsonify({"error": str(e)}), 500
    
    @app.route('/operations/matrix-multiply', methods=['POST'])
    def matrix_operation():
        """Multiply random matrices with configurable matrix size based on workload intensity"""
        start_time = time.time()
        
        try:
            # Parse and validate request data
            data = request.get_json() or {}
            validated = validate_matrix_request(data)
            workload_intensity = validated['workload_intensity']
            
            log_operation_start(logger, "matrix_multiply", workload_intensity=workload_intensity)
            
            # Perform matrix multiplication
            result = multiply_random_matrices(workload_intensity)
            execution_time = (time.time() - start_time) * 1000
            
            # Record metrics
            operation_counter.add(1, {"operation_type": "matrix_multiply"})
            operation_duration.record(execution_time, {"operation_type": "matrix_multiply"})
            operation_type_histogram.record(1, {"operation_type": "matrix_multiply"})
            
            response = {
                "operation_type": "matrix_multiply",
                "matrix_dimensions": result["matrix_dimensions"],
                "result_summary": result["result_summary"],
                "execution_time_ms": execution_time,
                "workload_intensity": workload_intensity,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
            log_operation_complete(logger, "matrix_multiply", execution_time, matrix_dimensions=result["matrix_dimensions"], workload_intensity=workload_intensity)
            print(f"✓ Matrix multiplication: {result['matrix_dimensions']['rows']}x{result['matrix_dimensions']['cols']} (intensity: {workload_intensity}, {execution_time:.2f}ms)")
            
            return jsonify(response)
            
        except (ValueError, TypeError) as e:
            return jsonify({"error": str(e)}), 400
        except Exception as e:
            log_operation_error(logger, "matrix_multiply", e, workload_intensity=workload_intensity)
            return jsonify({"error": str(e)}), 500
    
    return app


def main():
    """Main entry point for hal9000 service"""
    # Setup logging and telemetry
    setup_logging("hal9000")
    telemetry = setup_hal9000_telemetry()
    
    global tracer, meter, operation_counter, operation_duration, operation_type_histogram, telemetry_manager
    telemetry_manager = telemetry
    tracer = get_hal9000_tracer()
    meter = get_hal9000_meter()
    
    # Create metrics instruments
    operation_counter = meter.create_counter(
        "hal9000_operations_total",
        description="Total number of operations performed"
    )
    
    operation_duration = meter.create_histogram(
        "hal9000_operation_duration_ms",
        description="Operation execution time in milliseconds"
    )
    
    operation_type_histogram = meter.create_histogram(
        "hal9000_operation_type_distribution",
        description="Distribution of operation types"
    )
    
    hal9000_config = config.get_hal9000_config()
    
    logger.info("hal9000 service starting up", service="hal9000", port=hal9000_config["port"])
    
    print(f"🚀 Starting hal9000 service on {hal9000_config['host']}:{hal9000_config['port']}")
    print(f"📊 Workload intensity: {hal9000_config['workload_intensity']}")
    print(f"📡 Telemetry exporter: {config.get_exporter_type()}")
    
    # Create and run Flask app (after telemetry is set up)
    app = create_app()
    
    try:
        app.run(
            host=hal9000_config["host"],
            port=hal9000_config["port"],
            debug=False
        )
    except KeyboardInterrupt:
        logger.info("Received shutdown signal")
    finally:
        logger.info("hal9000 service shutting down")
        telemetry.shutdown()


if __name__ == "__main__":
    main()