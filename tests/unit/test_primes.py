"""
Unit tests for prime number generation
Tests the mathematical correctness and algorithm efficiency scaling
"""
import pytest
import time
from src.hal9000.operations import generate_primes


class TestPrimesFunction:
    """Unit tests for prime number generation function"""
    
    def test_primes_basic_sequences(self):
        """Test that prime generation returns correct values for known ranges"""
        test_cases = {
            2: [2],
            3: [2, 3],
            10: [2, 3, 5, 7],
            20: [2, 3, 5, 7, 11, 13, 17, 19],
            30: [2, 3, 5, 7, 11, 13, 17, 19, 23, 29],
            50: [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
        }
        
        for limit, expected in test_cases.items():
            result = generate_primes(limit, 0.5)  # Medium workload intensity
            assert result == expected, f"Primes up to {limit} should be {expected}, got {result}"
    
    def test_primes_workload_intensity_light(self):
        """Test prime generation with light workload (optimized sieve)"""
        limit = 100
        start_time = time.time()
        result = generate_primes(limit, 0.1)  # Light workload
        execution_time = time.time() - start_time
        
        # Should find all primes up to 100
        expected_count = 25  # There are 25 primes up to 100
        assert len(result) == expected_count
        
        # Verify some known primes are included
        assert 2 in result
        assert 97 in result  # 97 is the largest prime under 100
        
        # Light workload should be relatively fast
        assert execution_time < 2.0, "Light workload should complete quickly"
    
    def test_primes_workload_intensity_medium(self):
        """Test prime generation with medium workload (segmented sieve)"""
        limit = 100
        result = generate_primes(limit, 0.5)  # Medium workload
        
        # Should return correct count
        assert len(result) == 25  # 25 primes up to 100
        
        # Should be in ascending order
        assert result == sorted(result)
        
        # Should contain expected primes
        assert result[0] == 2   # First prime
        assert result[-1] == 97 # Last prime under 100
    
    def test_primes_workload_intensity_heavy(self):
        """Test prime generation with heavy workload (trial division)"""
        limit = 50  # Smaller limit for heavy workload to avoid long test times
        result = generate_primes(limit, 0.9)  # Heavy workload
        
        # Should return correct primes
        expected = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
        assert result == expected
    
    def test_primes_edge_cases(self):
        """Test edge cases for prime generation"""
        # Minimum valid limit
        assert generate_primes(2, 0.5) == [2]
        
        # Small limits
        assert generate_primes(3, 0.5) == [2, 3]
        assert generate_primes(4, 0.5) == [2, 3]
        assert generate_primes(5, 0.5) == [2, 3, 5]
    
    def test_primes_invalid_inputs(self):
        """Test that invalid inputs raise appropriate errors"""
        # Test invalid limit values
        with pytest.raises(ValueError, match="limit must be >= 2"):
            generate_primes(1, 0.5)
        
        with pytest.raises(ValueError, match="limit must be >= 2"):
            generate_primes(0, 0.5)
        
        with pytest.raises(ValueError, match="limit must be >= 2"):
            generate_primes(-1, 0.5)
        
        # Test invalid workload intensity values
        with pytest.raises(ValueError, match="workload_intensity must be between 0.1 and 1.0"):
            generate_primes(10, 0.05)  # Too low
        
        with pytest.raises(ValueError, match="workload_intensity must be between 0.1 and 1.0"):
            generate_primes(10, 1.5)   # Too high
    
    def test_primes_algorithm_consistency(self):
        """Test that different algorithms return the same results"""
        limit = 50
        
        # Test light, medium, and heavy workloads
        light_result = generate_primes(limit, 0.1)   # Sieve of Eratosthenes
        medium_result = generate_primes(limit, 0.5)  # Segmented sieve
        heavy_result = generate_primes(limit, 0.9)   # Trial division
        
        # All should return the same primes
        assert light_result == medium_result == heavy_result
        
        # Verify the result is correct
        expected = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
        assert light_result == expected
    
    def test_primes_result_properties(self):
        """Test mathematical properties of the prime results"""
        limit = 30
        result = generate_primes(limit, 0.5)
        
        # All results should be prime numbers
        for num in result:
            assert is_prime(num), f"{num} should be prime"
        
        # Should be in ascending order
        assert result == sorted(result)
        
        # Should not contain duplicates
        assert len(result) == len(set(result))
        
        # Should not contain numbers > limit
        assert all(num <= limit for num in result)
        
        # Should start with 2 (first prime)
        assert result[0] == 2
    
    def test_primes_performance_scaling(self):
        """Test that performance scales reasonably with input size"""
        # Test different sizes to ensure reasonable performance
        limits = [10, 50, 100]
        workload_intensity = 0.3
        
        execution_times = []
        
        for limit in limits:
            start_time = time.time()
            result = generate_primes(limit, workload_intensity)
            execution_time = time.time() - start_time
            execution_times.append(execution_time)
            
            # Basic sanity check
            assert len(result) > 0
            assert result[0] == 2
            assert all(num <= limit for num in result)
        
        # All should complete in reasonable time for unit tests
        for exec_time in execution_times:
            assert exec_time < 5.0, "Prime generation should complete in reasonable time"
    
    def test_primes_boundary_workload_intensities(self):
        """Test boundary values for workload intensity"""
        limit = 20
        
        # Test minimum valid workload intensity
        result_min = generate_primes(limit, 0.1)
        expected = [2, 3, 5, 7, 11, 13, 17, 19]
        assert result_min == expected
        
        # Test maximum valid workload intensity
        result_max = generate_primes(limit, 1.0)
        assert result_max == expected
        
        # Test algorithm transition boundaries
        result_boundary1 = generate_primes(limit, 0.4)  # Light/medium boundary
        result_boundary2 = generate_primes(limit, 0.7)  # Medium/heavy boundary
        
        assert result_boundary1 == expected
        assert result_boundary2 == expected


def is_prime(n: int) -> bool:
    """Helper function to check if a number is prime"""
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    
    for i in range(3, int(n**0.5) + 1, 2):
        if n % i == 0:
            return False
    
    return True
