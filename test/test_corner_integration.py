"""
Integration tests for the complete corner detection workflow.

These tests verify the full flow from image loading through corner detection,
manual adjustment, and state transitions. Tests use real synthetic images
and verify the contract guarantees hold throughout the workflow.
"""

import pytest
import numpy as np
import cv2

from lib import CornerSet, CornerDetector, default_corners


# =============================================================================
# Test Fixtures - Synthetic Images
# =============================================================================

@pytest.fixture
def detector():
    """Create a CornerDetector instance."""
    return CornerDetector()


@pytest.fixture
def blank_image():
    """Create a blank image (no document to detect)."""
    return np.ones((480, 640, 3), dtype=np.uint8) * 200


@pytest.fixture
def document_image():
    """Create an image with a clear document to detect."""
    img = np.ones((480, 640, 3), dtype=np.uint8) * 30
    cv2.rectangle(img, (80, 60), (560, 420), (255, 255, 255), -1)
    return img


@pytest.fixture
def small_image():
    """Create a small image."""
    return np.ones((100, 100, 3), dtype=np.uint8) * 128


@pytest.fixture
def large_image():
    """Create a large image with a document."""
    img = np.ones((1080, 1920, 3), dtype=np.uint8) * 50
    cv2.rectangle(img, (200, 100), (1720, 980), (255, 255, 255), -1)
    return img


# =============================================================================
# Simulated Workflow Helper
# =============================================================================

class CornerWorkflowSimulator:
    """
    Simulates the corner workflow without GUI dependencies.

    This class mirrors the key state and operations from DewarpGUI
    that relate to corner management.
    """

    def __init__(self):
        self.image = None
        self._corner_set = None
        self._pending_points = []
        self.detector = CornerDetector()

    @property
    def corner_set(self):
        return self._corner_set

    @property
    def points(self):
        if self._corner_set is not None:
            return list(self._corner_set.points)
        return self._pending_points

    def load_image(self, image):
        """Simulate loading an image (generates fallback corners)."""
        self.image = image
        h, w = image.shape[:2]
        self._corner_set = default_corners(w, h)
        self._pending_points = list(self._corner_set.points)

    def auto_detect(self):
        """Simulate clicking the Auto button."""
        if self.image is None:
            return
        result = self.detector.detect(self.image)
        self._corner_set = result
        self._pending_points = list(result.points)

    def adjust_corner(self, index, new_position):
        """Simulate dragging a corner to a new position."""
        if self._corner_set is None or index >= len(self._pending_points):
            return
        self._pending_points[index] = new_position
        self._corner_set = CornerSet(
            points=list(self._pending_points),
            source="manual"
        )

    def reset_points(self):
        """Simulate clicking the Reset button."""
        self._corner_set = None
        self._pending_points = []

    def has_valid_corners(self):
        """Check if we have a valid set of 4 corners."""
        return (
            self._corner_set is not None and
            len(self._corner_set.points) == 4
        )

    def corners_inside_bounds(self):
        """Check if all corners are inside image bounds."""
        if self.image is None or self._corner_set is None:
            return False
        h, w = self.image.shape[:2]
        for x, y in self._corner_set.points:
            if not (0 <= x <= w and 0 <= y <= h):
                return False
        return True


# =============================================================================
# Image Load Tests
# =============================================================================

class TestImageLoadGetsFallbackCorners:
    """Tests that loading an image produces fallback corners."""

    def test_load_blank_image_gets_corner_set(self, blank_image):
        """Loading a blank image produces a CornerSet."""
        sim = CornerWorkflowSimulator()
        sim.load_image(blank_image)

        assert sim.corner_set is not None
        assert isinstance(sim.corner_set, CornerSet)

    def test_load_image_source_is_fallback(self, blank_image):
        """Loaded image corners have source='fallback'."""
        sim = CornerWorkflowSimulator()
        sim.load_image(blank_image)

        assert sim.corner_set.source == "fallback"

    def test_load_image_has_four_points(self, blank_image):
        """Loaded image has exactly 4 corner points."""
        sim = CornerWorkflowSimulator()
        sim.load_image(blank_image)

        assert len(sim.corner_set.points) == 4
        assert len(sim.points) == 4

    def test_load_image_corners_inside_bounds(self, blank_image):
        """Loaded image corners are inside image bounds."""
        sim = CornerWorkflowSimulator()
        sim.load_image(blank_image)

        h, w = blank_image.shape[:2]
        for x, y in sim.corner_set.points:
            assert 0 < x < w, f"x={x} not in (0, {w})"
            assert 0 < y < h, f"y={y} not in (0, {h})"

    def test_load_document_image_gets_fallback(self, document_image):
        """Loading document image initially gets fallback (before auto-detect)."""
        sim = CornerWorkflowSimulator()
        sim.load_image(document_image)

        # Before auto-detect, source should be fallback
        assert sim.corner_set.source == "fallback"

    def test_load_various_sizes(self):
        """Loading images of various sizes all get valid corners."""
        sizes = [(100, 100), (640, 480), (1920, 1080), (50, 200), (200, 50)]

        for w, h in sizes:
            img = np.ones((h, w, 3), dtype=np.uint8) * 128
            sim = CornerWorkflowSimulator()
            sim.load_image(img)

            assert sim.has_valid_corners(), f"Failed for size {w}x{h}"
            assert sim.corners_inside_bounds(), f"Bounds check failed for {w}x{h}"


# =============================================================================
# Auto-Detection Tests
# =============================================================================

class TestAutoDetectUpdatesCorners:
    """Tests that auto-detection updates corners appropriately."""

    def test_auto_detect_on_document_sets_auto_source(self, document_image):
        """Auto-detect on clear document sets source='auto'."""
        sim = CornerWorkflowSimulator()
        sim.load_image(document_image)
        sim.auto_detect()

        assert sim.corner_set.source == "auto"

    def test_auto_detect_on_blank_keeps_fallback(self, blank_image):
        """Auto-detect on blank image keeps source='fallback'."""
        sim = CornerWorkflowSimulator()
        sim.load_image(blank_image)
        sim.auto_detect()

        assert sim.corner_set.source == "fallback"

    def test_auto_detect_still_has_four_points(self, document_image):
        """After auto-detect, still have exactly 4 points."""
        sim = CornerWorkflowSimulator()
        sim.load_image(document_image)
        sim.auto_detect()

        assert len(sim.corner_set.points) == 4

    def test_auto_detect_corners_inside_bounds(self, document_image):
        """After auto-detect, corners are inside bounds."""
        sim = CornerWorkflowSimulator()
        sim.load_image(document_image)
        sim.auto_detect()

        assert sim.corners_inside_bounds()

    def test_auto_detect_on_noise_uses_fallback(self):
        """Auto-detect on noise image uses fallback."""
        np.random.seed(42)
        noise = np.random.randint(0, 256, (480, 640, 3), dtype=np.uint8)

        sim = CornerWorkflowSimulator()
        sim.load_image(noise)
        sim.auto_detect()

        assert sim.corner_set.source == "fallback"
        assert sim.has_valid_corners()


# =============================================================================
# Manual Adjustment Tests
# =============================================================================

class TestManualAdjustmentSetsSource:
    """Tests that manual adjustment sets source='manual'."""

    def test_adjust_corner_sets_manual_source(self, blank_image):
        """Adjusting a corner sets source='manual'."""
        sim = CornerWorkflowSimulator()
        sim.load_image(blank_image)

        # Verify initial source
        assert sim.corner_set.source == "fallback"

        # Adjust a corner
        sim.adjust_corner(0, (50.0, 50.0))

        assert sim.corner_set.source == "manual"

    def test_adjust_after_auto_detect_sets_manual(self, document_image):
        """Adjusting after auto-detect changes source to 'manual'."""
        sim = CornerWorkflowSimulator()
        sim.load_image(document_image)
        sim.auto_detect()

        # Verify auto-detect source
        assert sim.corner_set.source == "auto"

        # Adjust a corner
        sim.adjust_corner(1, (500.0, 50.0))

        assert sim.corner_set.source == "manual"

    def test_adjusted_point_is_updated(self, blank_image):
        """Adjusted point has the new coordinates."""
        sim = CornerWorkflowSimulator()
        sim.load_image(blank_image)

        new_pos = (100.0, 100.0)
        sim.adjust_corner(0, new_pos)

        assert sim.corner_set.points[0] == new_pos

    def test_multiple_adjustments_stay_manual(self, blank_image):
        """Multiple adjustments keep source='manual'."""
        sim = CornerWorkflowSimulator()
        sim.load_image(blank_image)

        sim.adjust_corner(0, (50.0, 50.0))
        sim.adjust_corner(1, (550.0, 50.0))
        sim.adjust_corner(2, (550.0, 400.0))
        sim.adjust_corner(3, (50.0, 400.0))

        assert sim.corner_set.source == "manual"
        assert sim.has_valid_corners()

    def test_still_four_points_after_adjustment(self, blank_image):
        """Still have 4 points after adjustment."""
        sim = CornerWorkflowSimulator()
        sim.load_image(blank_image)
        sim.adjust_corner(0, (10.0, 10.0))

        assert len(sim.corner_set.points) == 4


# =============================================================================
# Workflow Sequence Tests
# =============================================================================

class TestCornersAlwaysValidAfterOperations:
    """Tests that corners remain valid through operation sequences."""

    def test_load_auto_manual_sequence(self, document_image):
        """Load -> Auto -> Manual sequence maintains valid corners."""
        sim = CornerWorkflowSimulator()

        # Load
        sim.load_image(document_image)
        assert sim.has_valid_corners()
        assert sim.corner_set.source == "fallback"

        # Auto
        sim.auto_detect()
        assert sim.has_valid_corners()
        assert sim.corner_set.source == "auto"

        # Manual
        sim.adjust_corner(0, (100.0, 80.0))
        assert sim.has_valid_corners()
        assert sim.corner_set.source == "manual"

    def test_load_reset_load_sequence(self, blank_image, document_image):
        """Load -> Reset -> Load sequence maintains valid corners."""
        sim = CornerWorkflowSimulator()

        # Load first image
        sim.load_image(blank_image)
        assert sim.has_valid_corners()

        # Reset
        sim.reset_points()
        assert sim.corner_set is None
        assert len(sim.points) == 0

        # Load second image
        sim.load_image(document_image)
        assert sim.has_valid_corners()
        assert sim.corner_set.source == "fallback"

    def test_multiple_auto_detect_calls(self, document_image, blank_image):
        """Multiple auto-detect calls maintain valid corners."""
        sim = CornerWorkflowSimulator()

        sim.load_image(document_image)
        sim.auto_detect()
        first_source = sim.corner_set.source

        # Auto-detect again (should be idempotent)
        sim.auto_detect()
        assert sim.has_valid_corners()
        assert sim.corner_set.source == first_source

    def test_complex_workflow_sequence(self, document_image, blank_image):
        """Complex workflow: load -> auto -> adjust -> reset -> load -> auto."""
        sim = CornerWorkflowSimulator()

        # Step 1: Load document
        sim.load_image(document_image)
        assert sim.has_valid_corners()

        # Step 2: Auto-detect
        sim.auto_detect()
        assert sim.has_valid_corners()
        assert sim.corner_set.source == "auto"

        # Step 3: Manual adjust
        sim.adjust_corner(0, (90.0, 70.0))
        assert sim.has_valid_corners()
        assert sim.corner_set.source == "manual"

        # Step 4: Reset
        sim.reset_points()
        assert not sim.has_valid_corners()

        # Step 5: Load blank image
        sim.load_image(blank_image)
        assert sim.has_valid_corners()
        assert sim.corner_set.source == "fallback"

        # Step 6: Auto-detect (should stay fallback for blank)
        sim.auto_detect()
        assert sim.has_valid_corners()
        assert sim.corner_set.source == "fallback"


# =============================================================================
# Error Resilience Tests
# =============================================================================

class TestErrorResilience:
    """Tests that the system handles errors gracefully."""

    def test_auto_detect_never_crashes(self):
        """Auto-detect handles various problematic images without crashing."""
        detector = CornerDetector()

        # Various potentially problematic images
        test_images = [
            np.zeros((10, 10, 3), dtype=np.uint8),  # Tiny black
            np.ones((10, 10, 3), dtype=np.uint8) * 255,  # Tiny white
            np.ones((1, 1000, 3), dtype=np.uint8) * 128,  # Very wide
            np.ones((1000, 1, 3), dtype=np.uint8) * 128,  # Very tall
            np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8),  # Noise
        ]

        for i, img in enumerate(test_images):
            result = detector.detect(img)
            assert isinstance(result, CornerSet), f"Failed for image {i}"
            assert len(result.points) == 4, f"Wrong point count for image {i}"

    def test_fallback_always_available(self):
        """Fallback corners can be generated for any valid dimensions."""
        test_dims = [
            (1, 1), (10, 10), (100, 100), (1000, 1000),
            (1, 1000), (1000, 1), (1920, 1080), (4096, 2160)
        ]

        for w, h in test_dims:
            result = default_corners(w, h)
            assert isinstance(result, CornerSet), f"Failed for {w}x{h}"
            assert len(result.points) == 4, f"Wrong points for {w}x{h}"
            assert result.source == "fallback", f"Wrong source for {w}x{h}"

    def test_adjust_invalid_index_safe(self, blank_image):
        """Adjusting invalid corner index doesn't crash."""
        sim = CornerWorkflowSimulator()
        sim.load_image(blank_image)

        # These should not raise exceptions
        sim.adjust_corner(10, (0, 0))  # Index out of range
        sim.adjust_corner(-1, (0, 0))  # Negative index

        # State should be unchanged
        assert sim.has_valid_corners()

    def test_operations_on_no_image_safe(self):
        """Operations without loading image don't crash."""
        sim = CornerWorkflowSimulator()

        # These should not raise exceptions
        sim.auto_detect()
        sim.adjust_corner(0, (0, 0))
        sim.reset_points()

        # State should be empty but valid
        assert sim.corner_set is None


# =============================================================================
# Source Transition Tests
# =============================================================================

class TestSourceTransitions:
    """Tests for valid source state transitions."""

    def test_fallback_to_auto_transition(self, document_image):
        """Source can transition from 'fallback' to 'auto'."""
        sim = CornerWorkflowSimulator()
        sim.load_image(document_image)
        assert sim.corner_set.source == "fallback"

        sim.auto_detect()
        assert sim.corner_set.source == "auto"

    def test_fallback_to_manual_transition(self, blank_image):
        """Source can transition from 'fallback' to 'manual'."""
        sim = CornerWorkflowSimulator()
        sim.load_image(blank_image)
        assert sim.corner_set.source == "fallback"

        sim.adjust_corner(0, (10.0, 10.0))
        assert sim.corner_set.source == "manual"

    def test_auto_to_manual_transition(self, document_image):
        """Source can transition from 'auto' to 'manual'."""
        sim = CornerWorkflowSimulator()
        sim.load_image(document_image)
        sim.auto_detect()
        assert sim.corner_set.source == "auto"

        sim.adjust_corner(0, (10.0, 10.0))
        assert sim.corner_set.source == "manual"

    def test_manual_stays_manual(self, blank_image):
        """Once 'manual', source stays 'manual' on further adjustments."""
        sim = CornerWorkflowSimulator()
        sim.load_image(blank_image)
        sim.adjust_corner(0, (10.0, 10.0))
        assert sim.corner_set.source == "manual"

        sim.adjust_corner(1, (590.0, 10.0))
        assert sim.corner_set.source == "manual"

        sim.adjust_corner(2, (590.0, 430.0))
        assert sim.corner_set.source == "manual"

    def test_reload_resets_to_fallback(self, blank_image, document_image):
        """Loading new image resets source to 'fallback'."""
        sim = CornerWorkflowSimulator()

        # Get to manual state
        sim.load_image(document_image)
        sim.auto_detect()
        sim.adjust_corner(0, (10.0, 10.0))
        assert sim.corner_set.source == "manual"

        # Load new image
        sim.load_image(blank_image)
        assert sim.corner_set.source == "fallback"
