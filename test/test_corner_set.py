"""
Unit tests for the CornerSet dataclass.

Tests cover:
- Valid construction with all source types
- Validation of points, source, and confidence
- Edge cases for coordinates
- The from_list() factory method
"""

import pytest
from lib.corner_set import CornerSet, default_corners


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


# =============================================================================
# Default Corners - Basic Functionality Tests
# =============================================================================

class TestDefaultCornersBasicFunctionality:
    """Tests for basic default_corners() functionality."""

    def test_returns_four_points(self):
        """default_corners returns exactly 4 points."""
        result = default_corners(100, 100)
        assert len(result.points) == 4

    def test_returns_corner_set(self):
        """default_corners returns a CornerSet instance."""
        result = default_corners(100, 100)
        assert isinstance(result, CornerSet)

    def test_source_is_fallback(self):
        """default_corners sets source to 'fallback'."""
        result = default_corners(100, 100)
        assert result.source == "fallback"

    def test_confidence_is_none(self):
        """default_corners sets confidence to None."""
        result = default_corners(100, 100)
        assert result.confidence is None

    def test_custom_inset_ratio(self):
        """default_corners respects custom inset_ratio."""
        result = default_corners(1000, 1000, inset_ratio=0.1)
        # With 10% inset on 1000px, inset should be 100px
        tl = result.points[0]
        assert tl[0] == pytest.approx(100.0)
        assert tl[1] == pytest.approx(100.0)

    def test_default_inset_ratio_is_three_percent(self):
        """default_corners uses 3% inset by default."""
        result = default_corners(1000, 1000)
        # With 3% inset on 1000px, inset should be 30px
        tl = result.points[0]
        assert tl[0] == pytest.approx(30.0)
        assert tl[1] == pytest.approx(30.0)


# =============================================================================
# Default Corners - Bounds Tests
# =============================================================================

class TestDefaultCornersInsideBounds:
    """Tests that default_corners produces points strictly inside image bounds."""

    def test_all_points_inside_bounds_small_image(self):
        """All points strictly inside bounds for small image (100x100)."""
        width, height = 100, 100
        result = default_corners(width, height)
        for x, y in result.points:
            assert 0 < x < width, f"x={x} not in (0, {width})"
            assert 0 < y < height, f"y={y} not in (0, {height})"

    def test_all_points_inside_bounds_large_image(self):
        """All points strictly inside bounds for large image (4000x3000)."""
        width, height = 4000, 3000
        result = default_corners(width, height)
        for x, y in result.points:
            assert 0 < x < width
            assert 0 < y < height

    def test_all_points_inside_bounds_wide_image(self):
        """All points strictly inside bounds for wide image (1920x1080)."""
        width, height = 1920, 1080
        result = default_corners(width, height)
        for x, y in result.points:
            assert 0 < x < width
            assert 0 < y < height

    def test_all_points_inside_bounds_tall_image(self):
        """All points strictly inside bounds for tall image (1080x1920)."""
        width, height = 1080, 1920
        result = default_corners(width, height)
        for x, y in result.points:
            assert 0 < x < width
            assert 0 < y < height

    def test_all_points_inside_bounds_square_image(self):
        """All points strictly inside bounds for square image (1000x1000)."""
        width, height = 1000, 1000
        result = default_corners(width, height)
        for x, y in result.points:
            assert 0 < x < width
            assert 0 < y < height

    def test_all_points_inside_bounds_tiny_image(self):
        """All points strictly inside bounds for tiny image (10x10)."""
        width, height = 10, 10
        result = default_corners(width, height)
        for x, y in result.points:
            assert 0 < x < width
            assert 0 < y < height

    def test_all_points_inside_bounds_with_max_inset(self):
        """All points inside bounds with near-maximum inset ratio (0.49)."""
        width, height = 100, 100
        result = default_corners(width, height, inset_ratio=0.49)
        for x, y in result.points:
            assert 0 < x < width
            assert 0 < y < height


# =============================================================================
# Default Corners - Geometry Tests
# =============================================================================

class TestDefaultCornersGeometry:
    """Tests for geometric properties of default_corners output."""

    def test_top_left_x_equals_bottom_left_x(self):
        """Top-left and bottom-left have same x coordinate."""
        result = default_corners(1000, 800)
        tl, _, _, bl = result.points
        assert tl[0] == bl[0]

    def test_top_right_x_equals_bottom_right_x(self):
        """Top-right and bottom-right have same x coordinate."""
        result = default_corners(1000, 800)
        _, tr, br, _ = result.points
        assert tr[0] == br[0]

    def test_top_left_y_equals_top_right_y(self):
        """Top-left and top-right have same y coordinate."""
        result = default_corners(1000, 800)
        tl, tr, _, _ = result.points
        assert tl[1] == tr[1]

    def test_bottom_left_y_equals_bottom_right_y(self):
        """Bottom-left and bottom-right have same y coordinate."""
        result = default_corners(1000, 800)
        _, _, br, bl = result.points
        assert bl[1] == br[1]

    def test_forms_rectangle(self):
        """Points form a proper rectangle (all angles 90 degrees)."""
        result = default_corners(1000, 800)
        tl, tr, br, bl = result.points

        # Check it's a rectangle: opposite sides equal, diagonals equal
        top_width = tr[0] - tl[0]
        bottom_width = br[0] - bl[0]
        left_height = bl[1] - tl[1]
        right_height = br[1] - tr[1]

        assert top_width == pytest.approx(bottom_width)
        assert left_height == pytest.approx(right_height)

    def test_symmetric_horizontal_inset(self):
        """Horizontal inset is symmetric (left inset equals right inset)."""
        width = 1000
        result = default_corners(width, 800)
        tl, tr, _, _ = result.points

        left_inset = tl[0]
        right_inset = width - tr[0]
        assert left_inset == pytest.approx(right_inset)

    def test_symmetric_vertical_inset(self):
        """Vertical inset is symmetric (top inset equals bottom inset)."""
        height = 800
        result = default_corners(1000, height)
        tl, _, br, _ = result.points

        top_inset = tl[1]
        bottom_inset = height - br[1]
        assert top_inset == pytest.approx(bottom_inset)

    def test_inset_proportional_to_dimension(self):
        """Inset is proportional to the respective dimension."""
        width, height = 1000, 500
        ratio = 0.05
        result = default_corners(width, height, inset_ratio=ratio)
        tl = result.points[0]

        expected_inset_x = width * ratio
        expected_inset_y = height * ratio

        assert tl[0] == pytest.approx(expected_inset_x)
        assert tl[1] == pytest.approx(expected_inset_y)

    def test_points_ordered_clockwise(self):
        """Points are ordered clockwise: TL, TR, BR, BL."""
        result = default_corners(1000, 800)
        tl, tr, br, bl = result.points

        # TL should be top-left (smallest x among top, smallest y among left)
        assert tl[0] < tr[0]  # TL left of TR
        assert tl[1] < bl[1]  # TL above BL

        # TR should be top-right
        assert tr[0] > tl[0]  # TR right of TL
        assert tr[1] < br[1]  # TR above BR

        # BR should be bottom-right
        assert br[0] > bl[0]  # BR right of BL
        assert br[1] > tr[1]  # BR below TR

        # BL should be bottom-left
        assert bl[0] < br[0]  # BL left of BR
        assert bl[1] > tl[1]  # BL below TL


# =============================================================================
# Default Corners - Validation Tests
# =============================================================================

class TestDefaultCornersValidation:
    """Tests for default_corners input validation."""

    def test_zero_width_raises_error(self):
        """ValueError raised for zero width."""
        with pytest.raises(ValueError, match="width must be a positive number"):
            default_corners(0, 100)

    def test_zero_height_raises_error(self):
        """ValueError raised for zero height."""
        with pytest.raises(ValueError, match="height must be a positive number"):
            default_corners(100, 0)

    def test_negative_width_raises_error(self):
        """ValueError raised for negative width."""
        with pytest.raises(ValueError, match="width must be a positive number"):
            default_corners(-100, 100)

    def test_negative_height_raises_error(self):
        """ValueError raised for negative height."""
        with pytest.raises(ValueError, match="height must be a positive number"):
            default_corners(100, -100)

    def test_inset_ratio_zero_raises_error(self):
        """ValueError raised for inset_ratio = 0."""
        with pytest.raises(ValueError, match="greater than 0"):
            default_corners(100, 100, inset_ratio=0)

    def test_inset_ratio_negative_raises_error(self):
        """ValueError raised for negative inset_ratio."""
        with pytest.raises(ValueError, match="greater than 0"):
            default_corners(100, 100, inset_ratio=-0.1)

    def test_inset_ratio_half_raises_error(self):
        """ValueError raised for inset_ratio = 0.5 (corners would meet)."""
        with pytest.raises(ValueError, match="less than 0.5"):
            default_corners(100, 100, inset_ratio=0.5)

    def test_inset_ratio_above_half_raises_error(self):
        """ValueError raised for inset_ratio > 0.5 (corners would cross)."""
        with pytest.raises(ValueError, match="less than 0.5"):
            default_corners(100, 100, inset_ratio=0.6)

    def test_inset_ratio_one_raises_error(self):
        """ValueError raised for inset_ratio = 1.0."""
        with pytest.raises(ValueError, match="less than 0.5"):
            default_corners(100, 100, inset_ratio=1.0)

    def test_width_as_string_raises_error(self):
        """ValueError raised for non-numeric width."""
        with pytest.raises(ValueError, match="width must be a positive number"):
            default_corners("100", 100)

    def test_height_as_string_raises_error(self):
        """ValueError raised for non-numeric height."""
        with pytest.raises(ValueError, match="height must be a positive number"):
            default_corners(100, "100")

    def test_inset_ratio_as_string_raises_error(self):
        """ValueError raised for non-numeric inset_ratio."""
        with pytest.raises(ValueError, match="inset_ratio must be a number"):
            default_corners(100, 100, inset_ratio="0.03")

    def test_width_as_none_raises_error(self):
        """ValueError raised for None width."""
        with pytest.raises(ValueError):
            default_corners(None, 100)

    def test_height_as_none_raises_error(self):
        """ValueError raised for None height."""
        with pytest.raises(ValueError):
            default_corners(100, None)


# =============================================================================
# Default Corners - Edge Cases
# =============================================================================

class TestDefaultCornersEdgeCases:
    """Tests for edge cases in default_corners."""

    def test_float_dimensions_accepted(self):
        """Float dimensions are accepted (converted internally)."""
        result = default_corners(100.5, 200.5)
        assert len(result.points) == 4
        # Points should still be inside bounds
        for x, y in result.points:
            assert 0 < x < 100.5
            assert 0 < y < 200.5

    def test_very_small_inset_ratio(self):
        """Very small inset_ratio works (0.001 = 0.1%)."""
        result = default_corners(1000, 1000, inset_ratio=0.001)
        tl = result.points[0]
        assert tl[0] == pytest.approx(1.0)
        assert tl[1] == pytest.approx(1.0)

    def test_near_max_inset_ratio(self):
        """Near-maximum inset_ratio works (0.499)."""
        result = default_corners(1000, 1000, inset_ratio=0.499)
        tl = result.points[0]
        tr = result.points[1]
        # Points should be very close together but not overlapping
        assert tl[0] == pytest.approx(499.0)
        assert tr[0] == pytest.approx(501.0)
        assert tr[0] > tl[0]  # Still a valid rectangle

    def test_very_large_dimensions(self):
        """Very large dimensions work correctly."""
        width, height = 100000, 100000
        result = default_corners(width, height)
        for x, y in result.points:
            assert 0 < x < width
            assert 0 < y < height

    def test_asymmetric_dimensions(self):
        """Asymmetric dimensions produce correct aspect ratio."""
        width, height = 1000, 100
        result = default_corners(width, height)
        tl, tr, br, bl = result.points

        rect_width = tr[0] - tl[0]
        rect_height = bl[1] - tl[1]

        # The inner rectangle should have same proportions as outer
        expected_width = width * (1 - 2 * 0.03)  # 94% of width
        expected_height = height * (1 - 2 * 0.03)  # 94% of height

        assert rect_width == pytest.approx(expected_width)
        assert rect_height == pytest.approx(expected_height)
