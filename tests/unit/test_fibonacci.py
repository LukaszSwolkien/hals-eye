"""
Unit tests for Fibonacci calculation
Tests the mathematical correctness and workload intensity behavior
"""
import pytest
import time
from src.hal9000.operations import calculate_fibonacci


class TestFibonacciFunction:
    """Unit tests for Fibonacci calculation function"""
    
    def test_fibonacci_basic_sequence(self):
        """Test that Fibonacci function returns correct values for known sequence"""
        expected_values = {
            1: 1, 2: 1, 3: 2, 4: 3, 5: 5, 6: 8, 7: 13, 8: 21, 9: 34, 10: 55
        }
        
        for n, expected in expected_values.items():
            result = calculate_fibonacci(n, 0.5)  # Medium workload intensity
            assert result == expected, f"Fibonacci({n}) should be {expected}, got {result}"
    
    def test_fibonacci_workload_intensity_light(self):
        """Test Fibonacci with light workload intensity (optimized algorithm)"""
        n = 15
        start_time = time.time()
        result = calculate_fibonacci(n, 0.1)  # Light workload
        execution_time = time.time() - start_time
        
        # Should return correct result
        assert result == 610  # 15th Fibonacci number
        
        # Light workload should be relatively fast
        assert execution_time < 1.0, "Light workload should complete quickly"
    
    def test_fibonacci_workload_intensity_medium(self):
        """Test Fibonacci with medium workload intensity (matrix algorithm)"""
        n = 15
        result = calculate_fibonacci(n, 0.5)  # Medium workload
        
        # Should return correct result regardless of algorithm
        assert result == 610  # 15th Fibonacci number
    
    def test_fibonacci_workload_intensity_heavy(self):
        """Test Fibonacci with heavy workload intensity (recursive with memo)"""
        n = 12  # Smaller n for heavy workload to avoid long test times
        result = calculate_fibonacci(n, 0.9)  # Heavy workload
        
        # Should return correct result
        assert result == 144  # 12th Fibonacci number
    
    def test_fibonacci_edge_cases(self):
        """Test edge cases for Fibonacci calculation"""
        # First two Fibonacci numbers
        assert calculate_fibonacci(1, 0.5) == 1
        assert calculate_fibonacci(2, 0.5) == 1
        
        # Larger Fibonacci number
        assert calculate_fibonacci(20, 0.2) == 6765
    
    def test_fibonacci_invalid_inputs(self):
        """Test that invalid inputs raise appropriate errors"""
        # Test invalid n values
        with pytest.raises(ValueError, match="n must be >= 1"):
            calculate_fibonacci(0, 0.5)
        
        with pytest.raises(ValueError, match="n must be >= 1"):
            calculate_fibonacci(-1, 0.5)
        
        # Test invalid workload intensity values
        with pytest.raises(ValueError, match="workload_intensity must be between 0.1 and 1.0"):
            calculate_fibonacci(5, 0.05)  # Too low
        
        with pytest.raises(ValueError, match="workload_intensity must be between 0.1 and 1.0"):
            calculate_fibonacci(5, 1.5)   # Too high
    
    def test_fibonacci_workload_intensity_affects_algorithm_choice(self):
        """Test that different workload intensities potentially use different algorithms"""
        n = 15
        
        # Test light, medium, and heavy workloads
        light_result = calculate_fibonacci(n, 0.1)
        medium_result = calculate_fibonacci(n, 0.5) 
        heavy_result = calculate_fibonacci(n, 0.9)
        
        # All should return the same correct result
        expected = 610
        assert light_result == expected
        assert medium_result == expected
        assert heavy_result == expected
    
    def test_fibonacci_consistency(self):
        """Test that multiple calls with same parameters return same result"""
        n = 10
        workload_intensity = 0.4
        
        result1 = calculate_fibonacci(n, workload_intensity)
        result2 = calculate_fibonacci(n, workload_intensity)
        result3 = calculate_fibonacci(n, workload_intensity)
        
        assert result1 == result2 == result3 == 55
    
    def test_fibonacci_boundary_workload_intensities(self):
        """Test boundary values for workload intensity"""
        n = 8
        
        # Test minimum valid workload intensity
        result_min = calculate_fibonacci(n, 0.1)
        assert result_min == 21
        
        # Test maximum valid workload intensity
        result_max = calculate_fibonacci(n, 1.0)
        assert result_max == 21
        
        # Test boundary conditions
        result_boundary1 = calculate_fibonacci(n, 0.3)  # Light/medium boundary
        result_boundary2 = calculate_fibonacci(n, 0.7)  # Medium/heavy boundary
        
        assert result_boundary1 == 21
        assert result_boundary2 == 21
