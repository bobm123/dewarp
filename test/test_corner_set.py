"""
Unit tests for the CornerSet dataclass.

Tests cover:
- Valid construction with all source types
- Validation of points, source, and confidence
- Edge cases for coordinates
- The from_list() factory method
"""

import pytest
from lib.corner_set import CornerSet


# =============================================================================
# Valid Construction Tests
# =============================================================================

class TestCornerSetValidConstruction:
    """Tests for valid CornerSet construction."""

    def test_create_with_source_auto_and_confidence(self):
        """CornerSet can be created with source='auto' and a confidence value."""
        points = [(0, 0), (100, 0), (100, 100), (0, 100)]
        cs = CornerSet(points=points, source="auto", confidence=0.85)

        assert cs.source == "auto"
        assert cs.confidence == 0.85
        assert len(cs.points) == 4

    def test_create_with_source_fallback(self):
        """CornerSet can be created with source='fallback' and no confidence."""
        points = [(10, 10), (90, 10), (90, 90), (10, 90)]
        cs = CornerSet(points=points, source="fallback", confidence=None)

        assert cs.source == "fallback"
        assert cs.confidence is None
        assert len(cs.points) == 4

    def test_create_with_source_manual(self):
        """CornerSet can be created with source='manual'."""
        points = [(5, 5), (95, 5), (95, 95), (5, 95)]
        cs = CornerSet(points=points, source="manual")

        assert cs.source == "manual"
        assert cs.confidence is None

    def test_confidence_defaults_to_none(self):
        """Confidence defaults to None when not specified."""
        points = [(0, 0), (1, 0), (1, 1), (0, 1)]
        cs = CornerSet(points=points, source="fallback")

        assert cs.confidence is None

    def test_from_list_with_tuples(self):
        """from_list() works with a list of tuples."""
        points = [(0, 0), (100, 0), (100, 100), (0, 100)]
        cs = CornerSet.from_list(points, source="manual")

        assert cs.source == "manual"
        assert len(cs.points) == 4
        assert cs.points[0] == (0.0, 0.0)

    def test_from_list_with_lists(self):
        """from_list() works with a list of lists."""
        points = [[0, 0], [100, 0], [100, 100], [0, 100]]
        cs = CornerSet.from_list(points, source="auto", confidence=0.9)

        assert cs.source == "auto"
        assert cs.confidence == 0.9
        assert len(cs.points) == 4

    def test_from_list_with_mixed_types(self):
        """from_list() works with mixed tuple/list input."""
        points = [(0, 0), [100, 0], (100, 100), [0, 100]]
        cs = CornerSet.from_list(points, source="fallback")

        assert len(cs.points) == 4

    def test_points_converted_to_float_tuples(self):
        """Points are normalized to tuples of floats."""
        points = [(0, 0), (100, 0), (100, 100), (0, 100)]
        cs = CornerSet(points=points, source="fallback")

        for point in cs.points:
            assert isinstance(point, tuple)
            assert isinstance(point[0], float)
            assert isinstance(point[1], float)


# =============================================================================
# Points Validation Tests
# =============================================================================

class TestCornerSetPointsValidation:
    """Tests for points validation."""

    def test_less_than_four_points_raises_error(self):
        """ValueError raised when fewer than 4 points provided."""
        with pytest.raises(ValueError, match="exactly 4 elements"):
            CornerSet(points=[(0, 0), (1, 0)], source="fallback")

    def test_more_than_four_points_raises_error(self):
        """ValueError raised when more than 4 points provided."""
        points = [(0, 0), (1, 0), (1, 1), (0, 1), (0.5, 0.5)]
        with pytest.raises(ValueError, match="exactly 4 elements"):
            CornerSet(points=points, source="fallback")

    def test_empty_points_raises_error(self):
        """ValueError raised for empty points list."""
        with pytest.raises(ValueError, match="exactly 4 elements"):
            CornerSet(points=[], source="fallback")

    def test_single_point_raises_error(self):
        """ValueError raised for single point."""
        with pytest.raises(ValueError, match="exactly 4 elements"):
            CornerSet(points=[(0, 0)], source="fallback")

    def test_three_points_raises_error(self):
        """ValueError raised for three points."""
        with pytest.raises(ValueError, match="exactly 4 elements"):
            CornerSet(points=[(0, 0), (1, 0), (1, 1)], source="fallback")

    def test_point_with_one_coordinate_raises_error(self):
        """ValueError raised when a point has only one coordinate."""
        with pytest.raises(ValueError, match="exactly 2 coordinates"):
            CornerSet(points=[(0,), (1, 0), (1, 1), (0, 1)], source="fallback")

    def test_point_with_three_coordinates_raises_error(self):
        """ValueError raised when a point has three coordinates."""
        with pytest.raises(ValueError, match="exactly 2 coordinates"):
            CornerSet(points=[(0, 0, 0), (1, 0), (1, 1), (0, 1)], source="fallback")

    def test_point_as_string_raises_error(self):
        """ValueError raised when a point is a string."""
        with pytest.raises(ValueError, match="must be a tuple or list"):
            CornerSet(points=["0,0", (1, 0), (1, 1), (0, 1)], source="fallback")

    def test_point_as_number_raises_error(self):
        """ValueError raised when a point is just a number."""
        with pytest.raises(ValueError, match="must be a tuple or list"):
            CornerSet(points=[0, (1, 0), (1, 1), (0, 1)], source="fallback")

    def test_non_numeric_x_coordinate_raises_error(self):
        """ValueError raised for non-numeric x coordinate."""
        with pytest.raises(ValueError, match="x-coordinate must be numeric"):
            CornerSet(points=[("a", 0), (1, 0), (1, 1), (0, 1)], source="fallback")

    def test_non_numeric_y_coordinate_raises_error(self):
        """ValueError raised for non-numeric y coordinate."""
        with pytest.raises(ValueError, match="y-coordinate must be numeric"):
            CornerSet(points=[(0, "b"), (1, 0), (1, 1), (0, 1)], source="fallback")

    def test_none_coordinate_raises_error(self):
        """ValueError raised when coordinate is None."""
        with pytest.raises(ValueError, match="must be numeric"):
            CornerSet(points=[(None, 0), (1, 0), (1, 1), (0, 1)], source="fallback")

    def test_points_not_a_list_raises_error(self):
        """ValueError raised when points is not a list."""
        with pytest.raises(ValueError, match="must be a list"):
            CornerSet(points="not a list", source="fallback")

    def test_points_as_tuple_raises_error(self):
        """ValueError raised when points is a tuple instead of list."""
        with pytest.raises(ValueError, match="must be a list"):
            CornerSet(points=((0, 0), (1, 0), (1, 1), (0, 1)), source="fallback")


# =============================================================================
# Source Validation Tests
# =============================================================================

class TestCornerSetSourceValidation:
    """Tests for source field validation."""

    def test_invalid_source_raises_error(self):
        """ValueError raised for invalid source value."""
        points = [(0, 0), (1, 0), (1, 1), (0, 1)]
        with pytest.raises(ValueError, match="must be one of"):
            CornerSet(points=points, source="invalid")

    def test_empty_source_raises_error(self):
        """ValueError raised for empty source string."""
        points = [(0, 0), (1, 0), (1, 1), (0, 1)]
        with pytest.raises(ValueError, match="must be one of"):
            CornerSet(points=points, source="")

    def test_source_with_typo_raises_error(self):
        """ValueError raised for misspelled source."""
        points = [(0, 0), (1, 0), (1, 1), (0, 1)]
        with pytest.raises(ValueError, match="must be one of"):
            CornerSet(points=points, source="Auto")  # Capital A

    def test_source_with_whitespace_raises_error(self):
        """ValueError raised for source with extra whitespace."""
        points = [(0, 0), (1, 0), (1, 1), (0, 1)]
        with pytest.raises(ValueError, match="must be one of"):
            CornerSet(points=points, source=" auto")


# =============================================================================
# Confidence Validation Tests
# =============================================================================

class TestCornerSetConfidenceValidation:
    """Tests for confidence field validation."""

    def test_confidence_below_zero_raises_error(self):
        """ValueError raised when confidence is negative."""
        points = [(0, 0), (1, 0), (1, 1), (0, 1)]
        with pytest.raises(ValueError, match="between 0.0 and 1.0"):
            CornerSet(points=points, source="auto", confidence=-0.1)

    def test_confidence_above_one_raises_error(self):
        """ValueError raised when confidence exceeds 1.0."""
        points = [(0, 0), (1, 0), (1, 1), (0, 1)]
        with pytest.raises(ValueError, match="between 0.0 and 1.0"):
            CornerSet(points=points, source="auto", confidence=1.5)

    def test_confidence_way_above_one_raises_error(self):
        """ValueError raised when confidence is way above 1.0."""
        points = [(0, 0), (1, 0), (1, 1), (0, 1)]
        with pytest.raises(ValueError, match="between 0.0 and 1.0"):
            CornerSet(points=points, source="auto", confidence=100)

    def test_confidence_as_string_raises_error(self):
        """ValueError raised when confidence is a string."""
        points = [(0, 0), (1, 0), (1, 1), (0, 1)]
        with pytest.raises(ValueError, match="must be a number or None"):
            CornerSet(points=points, source="auto", confidence="high")

    def test_confidence_zero_is_valid(self):
        """Confidence of 0.0 is valid (lowest confidence)."""
        points = [(0, 0), (1, 0), (1, 1), (0, 1)]
        cs = CornerSet(points=points, source="auto", confidence=0.0)
        assert cs.confidence == 0.0

    def test_confidence_one_is_valid(self):
        """Confidence of 1.0 is valid (highest confidence)."""
        points = [(0, 0), (1, 0), (1, 1), (0, 1)]
        cs = CornerSet(points=points, source="auto", confidence=1.0)
        assert cs.confidence == 1.0

    def test_confidence_converted_to_float(self):
        """Integer confidence is converted to float."""
        points = [(0, 0), (1, 0), (1, 1), (0, 1)]
        cs = CornerSet(points=points, source="auto", confidence=1)
        assert cs.confidence == 1.0
        assert isinstance(cs.confidence, float)


# =============================================================================
# Edge Cases for Coordinates
# =============================================================================

class TestCornerSetCoordinateEdgeCases:
    """Tests for edge cases in coordinate values."""

    def test_points_at_origin(self):
        """Points at (0, 0) are valid."""
        points = [(0, 0), (1, 0), (1, 1), (0, 1)]
        cs = CornerSet(points=points, source="fallback")
        assert cs.points[0] == (0.0, 0.0)

    def test_negative_coordinates_valid(self):
        """Negative coordinates are valid (document could be off-screen)."""
        points = [(-10, -10), (100, -10), (100, 100), (-10, 100)]
        cs = CornerSet(points=points, source="fallback")
        assert cs.points[0] == (-10.0, -10.0)

    def test_very_large_coordinates_valid(self):
        """Very large coordinates are valid."""
        points = [(0, 0), (100000, 0), (100000, 100000), (0, 100000)]
        cs = CornerSet(points=points, source="fallback")
        assert cs.points[1] == (100000.0, 0.0)

    def test_float_coordinates_valid(self):
        """Float coordinates are valid and preserved."""
        points = [(0.5, 0.5), (99.5, 0.5), (99.5, 99.5), (0.5, 99.5)]
        cs = CornerSet(points=points, source="fallback")
        assert cs.points[0] == (0.5, 0.5)

    def test_integer_coordinates_converted_to_float(self):
        """Integer coordinates are converted to float."""
        points = [(0, 0), (100, 0), (100, 100), (0, 100)]
        cs = CornerSet(points=points, source="fallback")
        assert cs.points[0] == (0.0, 0.0)
        assert isinstance(cs.points[0][0], float)

    def test_mixed_int_float_coordinates(self):
        """Mixed integer and float coordinates work."""
        points = [(0, 0.5), (100, 0), (100.5, 100), (0, 100)]
        cs = CornerSet(points=points, source="fallback")
        assert cs.points[0] == (0.0, 0.5)

    def test_very_small_float_coordinates(self):
        """Very small float coordinates are valid."""
        points = [(0.001, 0.001), (0.002, 0.001), (0.002, 0.002), (0.001, 0.002)]
        cs = CornerSet(points=points, source="fallback")
        assert cs.points[0][0] == pytest.approx(0.001)

    def test_scientific_notation_coordinates(self):
        """Coordinates in scientific notation are valid."""
        points = [(1e-5, 1e-5), (1e5, 1e-5), (1e5, 1e5), (1e-5, 1e5)]
        cs = CornerSet(points=points, source="fallback")
        assert cs.points[0] == (1e-5, 1e-5)


# =============================================================================
# Dataclass Behavior Tests
# =============================================================================

class TestCornerSetDataclassBehavior:
    """Tests for standard dataclass behavior."""

    def test_equality(self):
        """Two CornerSets with same values are equal."""
        points = [(0, 0), (1, 0), (1, 1), (0, 1)]
        cs1 = CornerSet(points=points, source="fallback")
        cs2 = CornerSet(points=points, source="fallback")
        assert cs1 == cs2

    def test_inequality_different_points(self):
        """CornerSets with different points are not equal."""
        cs1 = CornerSet(points=[(0, 0), (1, 0), (1, 1), (0, 1)], source="fallback")
        cs2 = CornerSet(points=[(0, 0), (2, 0), (2, 2), (0, 2)], source="fallback")
        assert cs1 != cs2

    def test_inequality_different_source(self):
        """CornerSets with different source are not equal."""
        points = [(0, 0), (1, 0), (1, 1), (0, 1)]
        cs1 = CornerSet(points=points, source="fallback")
        cs2 = CornerSet(points=points, source="manual")
        assert cs1 != cs2

    def test_repr_contains_key_info(self):
        """String representation contains key information."""
        points = [(0, 0), (1, 0), (1, 1), (0, 1)]
        cs = CornerSet(points=points, source="auto", confidence=0.5)
        repr_str = repr(cs)
        assert "CornerSet" in repr_str
        assert "auto" in repr_str
        assert "0.5" in repr_str
