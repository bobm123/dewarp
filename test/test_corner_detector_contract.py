"""
Contract tests for CornerDetector.

These tests verify the behavioral contract specified in DewarpCornersUpdateSpec.txt:
- Always returns exactly 4 corner points
- Never returns None
- Returns CornerSet with valid source ("auto" or "fallback")
- Handles all error cases gracefully with fallback corners

Tests use real synthetic images generated with numpy/opencv, not mocks.
"""

import pytest
import numpy as np
import cv2

from lib import CornerDetector, CornerSet


# =============================================================================
# Test Fixtures - Synthetic Image Generation
# =============================================================================

@pytest.fixture
def detector():
    """Create a fresh CornerDetector instance."""
    return CornerDetector()


@pytest.fixture
def blank_white_image():
    """Create a blank white image (no detectable features)."""
    return np.ones((480, 640, 3), dtype=np.uint8) * 255


@pytest.fixture
def blank_black_image():
    """Create a blank black image (no detectable features)."""
    return np.zeros((480, 640, 3), dtype=np.uint8)


@pytest.fixture
def noise_image():
    """Create a random noise image (no coherent features)."""
    np.random.seed(42)  # Reproducible randomness
    return np.random.randint(0, 256, (480, 640, 3), dtype=np.uint8)


@pytest.fixture
def gradient_image():
    """Create a gradient image (smooth transitions, no edges)."""
    img = np.zeros((480, 640, 3), dtype=np.uint8)
    for i in range(640):
        img[:, i] = int(255 * i / 639)
    return img


@pytest.fixture
def clear_document_image():
    """Create image with a clear white rectangle on dark background."""
    img = np.ones((480, 640, 3), dtype=np.uint8) * 30  # Dark gray background
    # Draw a white rectangle (document) with clear margins
    cv2.rectangle(img, (80, 60), (560, 420), (255, 255, 255), -1)
    return img


@pytest.fixture
def rotated_document_image():
    """Create image with a rotated document (quadrilateral, not axis-aligned)."""
    img = np.ones((480, 640, 3), dtype=np.uint8) * 30
    # Draw a rotated quadrilateral
    pts = np.array([[100, 80], [550, 100], [530, 400], [80, 380]], np.int32)
    cv2.fillPoly(img, [pts], (255, 255, 255))
    return img


@pytest.fixture
def low_contrast_document():
    """Create a low-contrast document (harder to detect)."""
    img = np.ones((480, 640, 3), dtype=np.uint8) * 128  # Medium gray
    # Slightly lighter rectangle
    cv2.rectangle(img, (80, 60), (560, 420), (160, 160, 160), -1)
    return img


@pytest.fixture
def small_image():
    """Create a very small image."""
    return np.ones((50, 50, 3), dtype=np.uint8) * 128


@pytest.fixture
def large_image():
    """Create a large image with a document."""
    img = np.ones((2000, 3000, 3), dtype=np.uint8) * 30
    cv2.rectangle(img, (300, 200), (2700, 1800), (255, 255, 255), -1)
    return img


def create_test_image(width, height, has_document=False):
    """Helper to create test images of arbitrary size."""
    img = np.ones((height, width, 3), dtype=np.uint8) * 50
    if has_document:
        margin_x = int(width * 0.1)
        margin_y = int(height * 0.1)
        cv2.rectangle(img, (margin_x, margin_y),
                     (width - margin_x, height - margin_y),
                     (255, 255, 255), -1)
    return img


# =============================================================================
# Contract Tests - Must Pass for ANY Image
# =============================================================================

class TestCornerDetectorContract:
    """Core contract tests that must pass for any valid image input."""

    def test_always_returns_corner_set_blank_white(self, detector, blank_white_image):
        """Contract: Always returns CornerSet instance (blank white)."""
        result = detector.detect(blank_white_image)
        assert isinstance(result, CornerSet)

    def test_always_returns_corner_set_blank_black(self, detector, blank_black_image):
        """Contract: Always returns CornerSet instance (blank black)."""
        result = detector.detect(blank_black_image)
        assert isinstance(result, CornerSet)

    def test_always_returns_corner_set_noise(self, detector, noise_image):
        """Contract: Always returns CornerSet instance (noise)."""
        result = detector.detect(noise_image)
        assert isinstance(result, CornerSet)

    def test_always_returns_corner_set_document(self, detector, clear_document_image):
        """Contract: Always returns CornerSet instance (clear document)."""
        result = detector.detect(clear_document_image)
        assert isinstance(result, CornerSet)

    def test_always_returns_four_points_blank(self, detector, blank_white_image):
        """Contract: Always returns exactly 4 points (blank)."""
        result = detector.detect(blank_white_image)
        assert len(result.points) == 4

    def test_always_returns_four_points_noise(self, detector, noise_image):
        """Contract: Always returns exactly 4 points (noise)."""
        result = detector.detect(noise_image)
        assert len(result.points) == 4

    def test_always_returns_four_points_document(self, detector, clear_document_image):
        """Contract: Always returns exactly 4 points (document)."""
        result = detector.detect(clear_document_image)
        assert len(result.points) == 4

    def test_source_is_valid_blank(self, detector, blank_white_image):
        """Contract: Source is 'auto' or 'fallback' (blank)."""
        result = detector.detect(blank_white_image)
        assert result.source in ("auto", "fallback")

    def test_source_is_valid_document(self, detector, clear_document_image):
        """Contract: Source is 'auto' or 'fallback' (document)."""
        result = detector.detect(clear_document_image)
        assert result.source in ("auto", "fallback")

    def test_points_inside_bounds_blank(self, detector, blank_white_image):
        """Contract: All points inside image bounds (blank)."""
        h, w = blank_white_image.shape[:2]
        result = detector.detect(blank_white_image)
        for x, y in result.points:
            assert 0 <= x <= w, f"x={x} outside [0, {w}]"
            assert 0 <= y <= h, f"y={y} outside [0, {h}]"

    def test_points_inside_bounds_document(self, detector, clear_document_image):
        """Contract: All points inside image bounds (document)."""
        h, w = clear_document_image.shape[:2]
        result = detector.detect(clear_document_image)
        for x, y in result.points:
            assert 0 <= x <= w, f"x={x} outside [0, {w}]"
            assert 0 <= y <= h, f"y={y} outside [0, {h}]"

    @pytest.mark.parametrize("width,height", [
        (100, 100),
        (640, 480),
        (1920, 1080),
        (1080, 1920),
        (50, 200),
        (200, 50),
    ])
    def test_contract_holds_for_various_sizes(self, detector, width, height):
        """Contract: Holds for various image dimensions."""
        img = create_test_image(width, height, has_document=False)
        result = detector.detect(img)

        assert isinstance(result, CornerSet)
        assert len(result.points) == 4
        assert result.source in ("auto", "fallback")

        for x, y in result.points:
            assert 0 <= x <= width
            assert 0 <= y <= height


# =============================================================================
# Fallback Behavior Tests
# =============================================================================

class TestCornerDetectorFallbackBehavior:
    """Tests for fallback corner behavior when detection fails."""

    def test_fallback_used_for_blank_white_image(self, detector, blank_white_image):
        """Blank white image should use fallback corners."""
        result = detector.detect(blank_white_image)
        assert result.source == "fallback"

    def test_fallback_used_for_blank_black_image(self, detector, blank_black_image):
        """Blank black image should use fallback corners."""
        result = detector.detect(blank_black_image)
        assert result.source == "fallback"

    def test_fallback_used_for_noise_image(self, detector, noise_image):
        """Random noise image should use fallback corners."""
        result = detector.detect(noise_image)
        assert result.source == "fallback"

    def test_fallback_used_for_gradient_image(self, detector, gradient_image):
        """Gradient image (no edges) should use fallback corners."""
        result = detector.detect(gradient_image)
        assert result.source == "fallback"

    def test_fallback_corners_form_rectangle(self, detector, blank_white_image):
        """Fallback corners should form a proper rectangle."""
        result = detector.detect(blank_white_image)
        tl, tr, br, bl = result.points

        # Check rectangle properties
        assert tl[0] == pytest.approx(bl[0])  # Left edge aligned
        assert tr[0] == pytest.approx(br[0])  # Right edge aligned
        assert tl[1] == pytest.approx(tr[1])  # Top edge aligned
        assert bl[1] == pytest.approx(br[1])  # Bottom edge aligned

    def test_fallback_corners_have_positive_area(self, detector, blank_white_image):
        """Fallback corners should define a region with positive area."""
        result = detector.detect(blank_white_image)
        tl, tr, br, bl = result.points

        width = tr[0] - tl[0]
        height = bl[1] - tl[1]

        assert width > 0
        assert height > 0

    def test_fallback_confidence_is_none(self, detector, blank_white_image):
        """Fallback corners should have confidence=None."""
        result = detector.detect(blank_white_image)
        assert result.confidence is None


# =============================================================================
# Auto-Detection Tests
# =============================================================================

class TestCornerDetectorAutoDetection:
    """Tests for successful auto-detection cases."""

    def test_auto_detection_on_clear_document(self, detector, clear_document_image):
        """Clear document on dark background should be auto-detected."""
        result = detector.detect(clear_document_image)
        assert result.source == "auto"

    def test_auto_detection_on_rotated_document(self, detector, rotated_document_image):
        """Rotated document should be auto-detected."""
        result = detector.detect(rotated_document_image)
        assert result.source == "auto"

    def test_detected_corners_approximate_document(self, detector, clear_document_image):
        """Detected corners should roughly match the document location."""
        result = detector.detect(clear_document_image)

        # The document is at (80, 60) to (560, 420)
        # Detected corners should be in that vicinity
        for x, y in result.points:
            # Allow some tolerance (within 50 pixels of document bounds)
            assert 30 < x < 610, f"x={x} too far from document"
            assert 10 < y < 470, f"y={y} too far from document"

    def test_detected_corners_ordered_correctly(self, detector, clear_document_image):
        """Detected corners should be ordered: TL, TR, BR, BL."""
        result = detector.detect(clear_document_image)
        tl, tr, br, bl = result.points

        # Top-left should have smaller x than top-right
        assert tl[0] < tr[0]
        # Top-left should have smaller y than bottom-left
        assert tl[1] < bl[1]
        # Bottom-right should have larger x than bottom-left
        assert br[0] > bl[0]
        # Bottom-right should have larger y than top-right
        assert br[1] > tr[1]

    def test_auto_detection_on_large_image(self, detector, large_image):
        """Auto-detection should work on large images."""
        result = detector.detect(large_image)
        assert result.source == "auto"
        assert len(result.points) == 4


# =============================================================================
# Input Validation Tests
# =============================================================================

class TestCornerDetectorInputValidation:
    """Tests for input validation and error handling."""

    def test_none_image_raises_value_error(self, detector):
        """None input should raise ValueError."""
        with pytest.raises(ValueError, match="cannot be None"):
            detector.detect(None)

    def test_non_array_raises_value_error(self, detector):
        """Non-array input should raise ValueError."""
        with pytest.raises(ValueError, match="must be a numpy array"):
            detector.detect("not an image")

    def test_list_raises_value_error(self, detector):
        """List input should raise ValueError."""
        with pytest.raises(ValueError, match="must be a numpy array"):
            detector.detect([[1, 2, 3], [4, 5, 6]])

    def test_1d_array_raises_value_error(self, detector):
        """1D array should raise ValueError."""
        with pytest.raises(ValueError, match="at least 2 dimensions"):
            detector.detect(np.array([1, 2, 3]))

    def test_empty_array_raises_value_error(self, detector):
        """Empty array should raise ValueError."""
        with pytest.raises(ValueError, match="dimensions must be positive"):
            detector.detect(np.array([]).reshape(0, 0, 3))


# =============================================================================
# Exception Handling Tests
# =============================================================================

class TestCornerDetectorExceptionHandling:
    """Tests for internal exception handling."""

    def test_grayscale_image_handled(self, detector):
        """Grayscale image (2D) should be handled gracefully."""
        gray_img = np.ones((100, 100), dtype=np.uint8) * 128
        # This might fail during cvtColor, but should return fallback
        result = detector.detect(gray_img)
        # Should either work or return fallback, not crash
        assert isinstance(result, CornerSet)
        assert len(result.points) == 4

    def test_rgba_image_handled(self, detector):
        """RGBA image (4 channels) should be handled gracefully."""
        rgba_img = np.ones((100, 100, 4), dtype=np.uint8) * 128
        result = detector.detect(rgba_img)
        # Should either work or return fallback, not crash
        assert isinstance(result, CornerSet)
        assert len(result.points) == 4

    def test_float_image_handled(self, detector):
        """Float image should be handled gracefully."""
        float_img = np.ones((100, 100, 3), dtype=np.float32) * 0.5
        result = detector.detect(float_img)
        # Should either work or return fallback, not crash
        assert isinstance(result, CornerSet)
        assert len(result.points) == 4

    def test_very_small_image_handled(self, detector, small_image):
        """Very small image should be handled gracefully."""
        result = detector.detect(small_image)
        assert isinstance(result, CornerSet)
        assert len(result.points) == 4
        # Points should still be inside bounds
        for x, y in result.points:
            assert 0 <= x <= 50
            assert 0 <= y <= 50


# =============================================================================
# Edge Cases
# =============================================================================

class TestCornerDetectorEdgeCases:
    """Tests for edge cases and unusual inputs."""

    def test_single_pixel_image(self, detector):
        """Single pixel image should return fallback."""
        img = np.ones((1, 1, 3), dtype=np.uint8) * 128
        result = detector.detect(img)
        assert isinstance(result, CornerSet)
        assert len(result.points) == 4
        assert result.source == "fallback"

    def test_very_wide_image(self, detector):
        """Very wide image should work."""
        img = create_test_image(1000, 50, has_document=False)
        result = detector.detect(img)
        assert isinstance(result, CornerSet)
        assert len(result.points) == 4

    def test_very_tall_image(self, detector):
        """Very tall image should work."""
        img = create_test_image(50, 1000, has_document=False)
        result = detector.detect(img)
        assert isinstance(result, CornerSet)
        assert len(result.points) == 4

    def test_document_at_edge(self, detector):
        """Document touching image edge should be handled."""
        img = np.ones((200, 200, 3), dtype=np.uint8) * 30
        # Document extends to edges
        cv2.rectangle(img, (0, 0), (150, 150), (255, 255, 255), -1)
        result = detector.detect(img)
        assert isinstance(result, CornerSet)
        assert len(result.points) == 4

    def test_multiple_documents(self, detector):
        """Image with multiple rectangles should return something valid."""
        img = np.ones((300, 300, 3), dtype=np.uint8) * 30
        cv2.rectangle(img, (20, 20), (100, 100), (255, 255, 255), -1)
        cv2.rectangle(img, (150, 150), (280, 280), (255, 255, 255), -1)
        result = detector.detect(img)
        assert isinstance(result, CornerSet)
        assert len(result.points) == 4

    def test_document_with_text_simulation(self, detector):
        """Document with simulated text (lines) should be detected."""
        img = np.ones((400, 300, 3), dtype=np.uint8) * 30
        cv2.rectangle(img, (30, 30), (270, 370), (255, 255, 255), -1)
        # Add some "text lines"
        for y in range(50, 350, 20):
            cv2.line(img, (50, y), (250, y), (0, 0, 0), 1)
        result = detector.detect(img)
        assert isinstance(result, CornerSet)
        assert len(result.points) == 4


# =============================================================================
# Consistency Tests
# =============================================================================

class TestCornerDetectorConsistency:
    """Tests for consistent behavior across multiple calls."""

    def test_same_image_same_result(self, detector, clear_document_image):
        """Same image should produce same result."""
        result1 = detector.detect(clear_document_image)
        result2 = detector.detect(clear_document_image)

        assert result1.source == result2.source
        assert result1.points == result2.points

    def test_copy_of_image_same_result(self, detector, clear_document_image):
        """Copy of image should produce same result."""
        img_copy = clear_document_image.copy()
        result1 = detector.detect(clear_document_image)
        result2 = detector.detect(img_copy)

        assert result1.source == result2.source
        assert result1.points == result2.points
