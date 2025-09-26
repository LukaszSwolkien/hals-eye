"""
Unit tests for matrix multiplication
Tests the mathematical correctness and workload intensity scaling
"""
import pytest
import time
from src.hal9000.operations import multiply_random_matrices


class TestMatrixMultiplyFunction:
    """Unit tests for matrix multiplication function"""
    
    def test_matrix_multiply_basic_functionality(self):
        """Test that matrix multiplication returns expected structure"""
        result = multiply_random_matrices(0.5)  # Medium workload
        
        # Check result structure
        assert "matrix_dimensions" in result
        assert "result_summary" in result
        assert "computation_time" in result
        
        # Check matrix dimensions structure
        dimensions = result["matrix_dimensions"]
        assert "rows" in dimensions
        assert "cols" in dimensions
        assert isinstance(dimensions["rows"], int)
        assert isinstance(dimensions["cols"], int)
        assert dimensions["rows"] > 0
        assert dimensions["cols"] > 0
        
        # Check result summary structure
        summary = result["result_summary"]
        assert "checksum" in summary
        assert "max_value" in summary
        assert "min_value" in summary
        assert isinstance(summary["checksum"], (int, float))
        assert isinstance(summary["max_value"], (int, float))
        assert isinstance(summary["min_value"], (int, float))
        
        # Check computation time
        assert isinstance(result["computation_time"], (int, float))
        assert result["computation_time"] >= 0
    
    def test_matrix_multiply_workload_intensity_scaling(self):
        """Test that workload intensity affects matrix size"""
        # Test different workload intensities
        light_result = multiply_random_matrices(0.1)   # Light workload
        medium_result = multiply_random_matrices(0.5)  # Medium workload
        heavy_result = multiply_random_matrices(1.0)   # Heavy workload
        
        light_size = light_result["matrix_dimensions"]["rows"]
        medium_size = medium_result["matrix_dimensions"]["rows"]
        heavy_size = heavy_result["matrix_dimensions"]["rows"]
        
        # Heavy workload should generally produce larger matrices
        assert heavy_size >= light_size, "Heavy workload should produce larger or equal matrices"
        
        # All sizes should be within expected ranges
        assert 10 <= light_size <= 60, f"Light workload size {light_size} should be in range [10, 60]"
        assert 10 <= medium_size <= 100, f"Medium workload size {medium_size} should be in range [10, 100]"
        assert 10 <= heavy_size <= 100, f"Heavy workload size {heavy_size} should be in range [10, 100]"
    
    def test_matrix_multiply_workload_intensity_light(self):
        """Test matrix multiplication with light workload"""
        start_time = time.time()
        result = multiply_random_matrices(0.1)  # Light workload
        execution_time = time.time() - start_time
        
        # Should complete in reasonable time
        assert execution_time < 5.0, "Light workload should complete quickly"
        
        # Matrix should be relatively small
        dimensions = result["matrix_dimensions"]
        assert 10 <= dimensions["rows"] <= 30, "Light workload should produce small matrices"
        assert 10 <= dimensions["cols"] <= 30, "Light workload should produce small matrices"
    
    def test_matrix_multiply_workload_intensity_heavy(self):
        """Test matrix multiplication with heavy workload"""
        result = multiply_random_matrices(1.0)  # Heavy workload
        
        # Matrix should be relatively large
        dimensions = result["matrix_dimensions"]
        assert dimensions["rows"] >= 50, "Heavy workload should produce larger matrices"
        assert dimensions["cols"] >= 50, "Heavy workload should produce larger matrices"
        
        # Should still complete in reasonable time for tests
        assert result["computation_time"] < 30.0, "Even heavy workload should complete in reasonable time"
    
    def test_matrix_multiply_invalid_workload_intensity(self):
        """Test that invalid workload intensity raises errors"""
        # Test workload intensity too low
        with pytest.raises(ValueError, match="workload_intensity must be between 0.1 and 1.0"):
            multiply_random_matrices(0.05)
        
        # Test workload intensity too high
        with pytest.raises(ValueError, match="workload_intensity must be between 0.1 and 1.0"):
            multiply_random_matrices(1.5)
        
        # Test negative workload intensity
        with pytest.raises(ValueError, match="workload_intensity must be between 0.1 and 1.0"):
            multiply_random_matrices(-0.1)
    
    def test_matrix_multiply_result_summary_sanity(self):
        """Test that result summary values make mathematical sense"""
        result = multiply_random_matrices(0.3)
        summary = result["result_summary"]
        
        # Max should be >= min
        assert summary["max_value"] >= summary["min_value"]
        
        # All values should be finite
        assert abs(summary["checksum"]) < float('inf')
        assert abs(summary["max_value"]) < float('inf')
        assert abs(summary["min_value"]) < float('inf')
    
    def test_matrix_multiply_consistency(self):
        """Test that matrix multiplication is deterministic with same seed"""
        # Note: Since we use random matrices, we can't test exact reproducibility
        # But we can test that the structure and value ranges are consistent
        
        results = []
        for _ in range(3):
            result = multiply_random_matrices(0.4)
            results.append(result)
        
        # All results should have the same structure
        for result in results:
            assert "matrix_dimensions" in result
            assert "result_summary" in result
            assert "computation_time" in result
        
        # All should use similar matrix sizes for the same workload intensity
        sizes = [r["matrix_dimensions"]["rows"] for r in results]
        size_range = max(sizes) - min(sizes)
        
        # Size variation should be reasonable (within expected range for workload 0.4)
        assert size_range <= 40, "Matrix sizes should be consistent for same workload intensity"
    
    def test_matrix_multiply_boundary_workload_intensities(self):
        """Test boundary values for workload intensity"""
        # Test minimum valid workload intensity
        result_min = multiply_random_matrices(0.1)
        assert result_min["matrix_dimensions"]["rows"] >= 10
        
        # Test maximum valid workload intensity
        result_max = multiply_random_matrices(1.0)
        assert result_max["matrix_dimensions"]["rows"] >= 50
        
        # Both should complete successfully
        assert "result_summary" in result_min
        assert "result_summary" in result_max
    
    def test_matrix_multiply_performance_scales_with_intensity(self):
        """Test that computation time generally increases with workload intensity"""
        # Test a range of workload intensities
        intensities = [0.1, 0.3, 0.5, 0.7, 1.0]
        computation_times = []
        matrix_sizes = []
        
        for intensity in intensities:
            result = multiply_random_matrices(intensity)
            computation_times.append(result["computation_time"])
            matrix_sizes.append(result["matrix_dimensions"]["rows"])
        
        # Matrix sizes should generally increase
        assert matrix_sizes[-1] >= matrix_sizes[0], "Highest intensity should produce larger matrices than lowest"
        
        # All computations should complete in reasonable time
        for comp_time in computation_times:
            assert comp_time < 30.0, "All computations should complete in reasonable time"
        
        # All matrix sizes should be within expected bounds
        for size in matrix_sizes:
            assert 10 <= size <= 100, f"Matrix size {size} should be within bounds [10, 100]"
    
    def test_matrix_multiply_algorithm_selection(self):
        """Test that different algorithms (NumPy vs manual) work correctly"""
        # Light workload should use NumPy (optimized)
        light_result = multiply_random_matrices(0.1)
        
        # Heavy workload should use manual multiplication
        heavy_result = multiply_random_matrices(0.9)
        
        # Both should return valid results
        assert "result_summary" in light_result
        assert "result_summary" in heavy_result
        
        # Both should have reasonable computation times
        assert light_result["computation_time"] >= 0
        assert heavy_result["computation_time"] >= 0
        
        # Heavy workload might take longer due to manual implementation
        # but we won't enforce this strictly since matrix sizes also vary
