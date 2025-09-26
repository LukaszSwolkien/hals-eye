"""
Mathematical operations for hal9000 service
Implements Fibonacci, prime generation, and matrix multiplication with workload intensity scaling
"""
import time
import random
import math
from typing import List, Dict, Any, Tuple
import numpy as np


def calculate_fibonacci(n: int, workload_intensity: float) -> int:
    """
    Calculate the nth Fibonacci number with configurable workload intensity.
    
    Args:
        n: Position in Fibonacci sequence (must be >= 1)
        workload_intensity: Controls algorithm complexity (0.1 = optimized, 1.0 = basic recursive)
    
    Returns:
        The nth Fibonacci number
    
    Raises:
        ValueError: If n < 1 or workload_intensity not in [0.1, 1.0]
    """
    if n < 1:
        raise ValueError("n must be >= 1")
    if not 0.1 <= workload_intensity <= 1.0:
        raise ValueError("workload_intensity must be between 0.1 and 1.0")
    
    # Choose algorithm based on workload intensity
    if workload_intensity <= 0.3:
        # Optimized iterative approach for light workload
        return _fibonacci_iterative(n)
    elif workload_intensity <= 0.7:
        # Matrix exponentiation for medium workload
        return _fibonacci_matrix(n)
    else:
        # Basic recursive with memoization for heavy workload
        return _fibonacci_recursive_memo(n, {})


def _fibonacci_iterative(n: int) -> int:
    """Fast iterative Fibonacci calculation"""
    if n <= 2:
        return 1
    
    a, b = 1, 1
    for _ in range(3, n + 1):
        a, b = b, a + b
    return b


def _fibonacci_matrix(n: int) -> int:
    """Matrix exponentiation Fibonacci (medium complexity)"""
    if n <= 2:
        return 1
    
    def matrix_multiply(A: List[List[int]], B: List[List[int]]) -> List[List[int]]:
        return [[A[0][0] * B[0][0] + A[0][1] * B[1][0],
                 A[0][0] * B[0][1] + A[0][1] * B[1][1]],
                [A[1][0] * B[0][0] + A[1][1] * B[1][0],
                 A[1][0] * B[0][1] + A[1][1] * B[1][1]]]
    
    def matrix_power(matrix: List[List[int]], power: int) -> List[List[int]]:
        if power == 1:
            return matrix
        if power % 2 == 0:
            half = matrix_power(matrix, power // 2)
            return matrix_multiply(half, half)
        else:
            return matrix_multiply(matrix, matrix_power(matrix, power - 1))
    
    base_matrix = [[1, 1], [1, 0]]
    result_matrix = matrix_power(base_matrix, n - 1)
    return result_matrix[0][0]


def _fibonacci_recursive_memo(n: int, memo: Dict[int, int]) -> int:
    """Recursive Fibonacci with memoization (higher complexity)"""
    if n in memo:
        return memo[n]
    
    if n <= 2:
        return 1
    
    # Add some computational overhead for heavy workload simulation
    time.sleep(0.001)  # Small delay to simulate computation
    
    memo[n] = _fibonacci_recursive_memo(n - 1, memo) + _fibonacci_recursive_memo(n - 2, memo)
    return memo[n]


def generate_primes(limit: int, workload_intensity: float) -> List[int]:
    """
    Generate all prime numbers up to the given limit.
    
    Args:
        limit: Upper bound for prime generation (must be >= 2)
        workload_intensity: Controls algorithm efficiency (0.1 = optimized sieve, 1.0 = basic trial division)
    
    Returns:
        List of prime numbers up to limit
    
    Raises:
        ValueError: If limit < 2 or workload_intensity not in [0.1, 1.0]
    """
    if limit < 2:
        raise ValueError("limit must be >= 2")
    if not 0.1 <= workload_intensity <= 1.0:
        raise ValueError("workload_intensity must be between 0.1 and 1.0")
    
    # Choose algorithm based on workload intensity
    if workload_intensity <= 0.4:
        # Optimized Sieve of Eratosthenes for light workload
        return _sieve_of_eratosthenes(limit)
    elif workload_intensity <= 0.7:
        # Segmented sieve for medium workload
        return _segmented_sieve(limit)
    else:
        # Basic trial division for heavy workload
        return _trial_division_primes(limit)


def _sieve_of_eratosthenes(limit: int) -> List[int]:
    """Optimized Sieve of Eratosthenes algorithm"""
    if limit < 2:
        return []
    
    # Boolean array "prime[0..limit]" and initialize all entries as true
    prime = [True] * (limit + 1)
    prime[0] = prime[1] = False
    
    p = 2
    while p * p <= limit:
        if prime[p]:
            # Update all multiples of p
            for i in range(p * p, limit + 1, p):
                prime[i] = False
        p += 1
    
    # Collect all prime numbers
    return [i for i in range(2, limit + 1) if prime[i]]


def _segmented_sieve(limit: int) -> List[int]:
    """Segmented sieve algorithm (medium complexity)"""
    if limit < 2:
        return []
    
    # First, find all primes up to sqrt(limit) using simple sieve
    sqrt_limit = int(math.sqrt(limit)) + 1
    base_primes = _sieve_of_eratosthenes(sqrt_limit)
    
    primes = base_primes.copy()
    
    # Process segments of size sqrt(limit)
    segment_size = max(sqrt_limit, 32768)
    
    for low in range(sqrt_limit + 1, limit + 1, segment_size):
        high = min(low + segment_size - 1, limit)
        
        # Create boolean array for current segment
        segment = [True] * (high - low + 1)
        
        # Mark multiples of base primes in current segment
        for prime in base_primes:
            # Find the minimum number in [low, high] that is a multiple of prime
            start = max(prime * prime, (low + prime - 1) // prime * prime)
            
            for i in range(start, high + 1, prime):
                segment[i - low] = False
        
        # Add primes from current segment
        for i in range(len(segment)):
            if segment[i] and (low + i) > sqrt_limit:
                primes.append(low + i)
    
    return primes


def _trial_division_primes(limit: int) -> List[int]:
    """Basic trial division algorithm (high complexity)"""
    if limit < 2:
        return []
    
    primes = []
    
    for num in range(2, limit + 1):
        is_prime = True
        
        # Check divisibility up to sqrt(num)
        for i in range(2, int(math.sqrt(num)) + 1):
            if num % i == 0:
                is_prime = False
                break
            
            # Add computational overhead for heavy workload
            if len(str(num)) > 2:  # For larger numbers
                time.sleep(0.0001)  # Tiny delay to simulate computation
        
        if is_prime:
            primes.append(num)
    
    return primes


def multiply_random_matrices(workload_intensity: float) -> Dict[str, Any]:
    """
    Generate and multiply two random matrices with size based on workload intensity.
    
    Args:
        workload_intensity: Controls matrix size (0.1 = small matrices, 1.0 = large matrices)
    
    Returns:
        Dictionary containing matrix dimensions and result summary (not full result for memory efficiency)
    
    Raises:
        ValueError: If workload_intensity not in [0.1, 1.0]
    """
    if not 0.1 <= workload_intensity <= 1.0:
        raise ValueError("workload_intensity must be between 0.1 and 1.0")
    
    # Calculate matrix dimensions based on workload intensity
    # Light workload: 10x10 to 20x20 matrices
    # Heavy workload: 50x50 to 100x100 matrices
    min_size = 10 + int(40 * workload_intensity)  # 10 to 50
    max_size = 20 + int(80 * workload_intensity)  # 20 to 100
    
    rows = random.randint(min_size, max_size)
    cols = random.randint(min_size, max_size)
    
    # Generate random matrices
    matrix_a = np.random.randint(-10, 11, size=(rows, cols))
    matrix_b = np.random.randint(-10, 11, size=(cols, rows))  # Ensure multiplication is valid
    
    # Perform matrix multiplication
    start_time = time.time()
    
    if workload_intensity <= 0.3:
        # Use optimized NumPy multiplication for light workload
        result = np.dot(matrix_a, matrix_b)
    else:
        # Use manual multiplication for heavier workload
        result = _manual_matrix_multiply(matrix_a.tolist(), matrix_b.tolist())
        result = np.array(result)
    
    execution_time = time.time() - start_time
    
    # Calculate result summary (don't return full matrix for memory efficiency)
    result_summary = {
        "checksum": float(np.sum(result)),
        "max_value": float(np.max(result)),
        "min_value": float(np.min(result))
    }
    
    return {
        "matrix_dimensions": {"rows": rows, "cols": cols},
        "result_summary": result_summary,
        "computation_time": execution_time
    }


def _manual_matrix_multiply(a: List[List[int]], b: List[List[int]]) -> List[List[float]]:
    """Manual matrix multiplication implementation (higher computational cost)"""
    rows_a, cols_a = len(a), len(a[0])
    rows_b, cols_b = len(b), len(b[0])
    
    if cols_a != rows_b:
        raise ValueError("Invalid matrix dimensions for multiplication")
    
    # Initialize result matrix
    result = [[0.0 for _ in range(cols_b)] for _ in range(rows_a)]
    
    # Perform multiplication
    for i in range(rows_a):
        for j in range(cols_b):
            for k in range(cols_a):
                result[i][j] += a[i][k] * b[k][j]
    
    return result


def get_operation_info(operation_type: str) -> Dict[str, Any]:
    """
    Get information about available operations.
    
    Args:
        operation_type: Type of operation (fibonacci, primes, matrix_multiply)
    
    Returns:
        Dictionary with operation information
    """
    operations = {
        "fibonacci": {
            "description": "Calculate nth Fibonacci number",
            "input_parameters": ["n", "workload_intensity"],
            "complexity_scaling": "Algorithm selection based on workload intensity"
        },
        "primes": {
            "description": "Generate prime numbers up to limit",
            "input_parameters": ["limit", "workload_intensity"],
            "complexity_scaling": "Algorithm efficiency based on workload intensity"
        },
        "matrix_multiply": {
            "description": "Multiply two random matrices",
            "input_parameters": ["workload_intensity"],
            "complexity_scaling": "Matrix size and algorithm based on workload intensity"
        }
    }
    
    return operations.get(operation_type, {"error": "Unknown operation type"})
