# Corner Detection Implementation Checklist

**Specification**: `DewarpCornersUpdateSpec.txt`
**Implementation Plan**: `prompt_plan.md`
**Started**: 2026-02-03
**Last Updated**: 2026-02-03

---

## Phase 1: CornerSet Data Structure

### Prompt 1: Create CornerSet Dataclass
- [x] Create `lib/corner_set.py`
- [x] Define CornerSet dataclass with fields:
  - [x] `points`: list of 4 tuples (x, y)
  - [x] `source`: Literal["auto", "fallback", "manual"]
  - [x] `confidence`: Optional[float]
- [x] Add `__post_init__` validation:
  - [x] Exactly 4 points
  - [x] Each point is tuple of 2 numeric values
  - [x] Valid source value
  - [x] Confidence is None or 0.0-1.0
- [x] Add `from_list()` class method
- [x] Add docstring with point ordering explanation
- [x] Verify file runs without errors: `python -c "from lib.corner_set import CornerSet"`

### Prompt 2: Add CornerSet Unit Tests
- [x] Create `test/test_corner_set.py`
- [x] Test valid construction:
  - [x] CornerSet with source="auto" and confidence
  - [x] CornerSet with source="fallback" and confidence=None
  - [x] CornerSet with source="manual"
  - [x] Using `from_list()` class method
- [x] Test validation failures (ValueError):
  - [x] Less than 4 points
  - [x] More than 4 points
  - [x] Points with wrong tuple length
  - [x] Invalid source value
  - [x] Confidence out of range
  - [x] Non-numeric point values
- [x] Test edge cases:
  - [x] Points at (0, 0)
  - [x] Negative coordinates
  - [x] Very large coordinates
  - [x] Integer vs float coordinates
- [x] Run tests: `pytest test/test_corner_set.py -v`
- [x] All tests pass (45 tests)

### Prompt 3: Export CornerSet from lib package
- [x] Update `lib/__init__.py`
- [x] Add import for CornerSet
- [x] Add 'CornerSet' to `__all__`
- [x] Verify import: `python -c "from lib import CornerSet; print(CornerSet)"`

---

## Phase 2: Fallback Corner Generation

### Prompt 4: Create Fallback Corner Generator
- [x] Add `default_corners()` function to `lib/corner_set.py`
- [x] Function signature: `default_corners(width, height, inset_ratio=0.03) -> CornerSet`
- [x] Calculate inset from edges
- [x] Generate 4 corners:
  - [x] Top-left: (inset_x, inset_y)
  - [x] Top-right: (width - inset_x, inset_y)
  - [x] Bottom-right: (width - inset_x, height - inset_y)
  - [x] Bottom-left: (inset_x, height - inset_y)
- [x] Return CornerSet with source="fallback"
- [x] Add validation:
  - [x] Positive width/height
  - [x] inset_ratio between 0 and 0.5
- [x] Add docstring
- [x] Update `lib/__init__.py` to export `default_corners`
- [x] Verify: `python -c "from lib import default_corners; print(default_corners(100, 100))"`

### Prompt 5: Add Fallback Corner Tests
- [x] Add tests to `test/test_corner_set.py`
- [x] Test valid cases:
  - [x] Returns exactly 4 points
  - [x] source == "fallback"
  - [x] confidence == None
  - [x] All points strictly inside bounds
  - [x] Symmetric placement
  - [x] Custom inset_ratio works
- [x] Test various image dimensions:
  - [x] Small (100x100)
  - [x] Large (4000x3000)
  - [x] Wide (1920x1080)
  - [x] Tall (1080x1920)
  - [x] Square (1000x1000)
- [x] Test validation failures:
  - [x] Zero width or height
  - [x] Negative dimensions
  - [x] inset_ratio = 0
  - [x] inset_ratio >= 0.5
- [x] Test geometry invariants:
  - [x] TL.x == BL.x
  - [x] TR.x == BR.x
  - [x] TL.y == TR.y
  - [x] BL.y == BR.y
- [x] Run tests: `pytest test/test_corner_set.py -v`
- [x] All tests pass (86 tests total: 45 CornerSet + 41 default_corners)

---

## Phase 3: Update CornerDetector Contract

### Prompt 6: Update CornerDetector to Return CornerSet
- [x] Modify `lib/corner_detector.py`
- [x] Add imports: CornerSet, default_corners
- [x] Update `detect()` method:
  - [x] Change return type to CornerSet
  - [x] On success: return CornerSet(points, source="auto")
  - [x] On failure: return default_corners(width, height)
  - [x] Never return None
  - [x] Catch all exceptions internally
- [x] Update docstring
- [x] Add image validation:
  - [x] None image raises ValueError
  - [x] Invalid shape raises ValueError
- [x] Verify: `python -c "from lib import CornerDetector; print(CornerDetector)"`

### Prompt 7: Add CornerDetector Contract Tests
- [x] Create `test/test_corner_detector_contract.py`
- [x] Create helper to generate synthetic test images:
  - [x] White rectangle on black background
  - [x] Blank white image
  - [x] Blank black image
  - [x] Random noise image
- [x] Contract tests (must pass for ANY image):
  - [x] Always returns CornerSet instance
  - [x] Always returns exactly 4 points
  - [x] All points inside image bounds
  - [x] source is "auto" or "fallback"
- [x] Fallback behavior tests:
  - [x] Blank image gets fallback
  - [x] Noise image gets fallback
  - [x] Fallback geometry is valid
- [x] Auto-detection tests:
  - [x] Clear document gets source="auto"
  - [x] Detected corners are reasonable
- [x] Exception handling tests:
  - [x] None input raises ValueError
  - [x] Internal errors return fallback
- [x] Use pytest fixtures
- [x] Run tests: `pytest test/test_corner_detector_contract.py -v`
- [x] All tests pass (46 tests)

---

## Phase 4: GUI Integration

### Prompt 8: Update GUI to Store CornerSet
- [x] Modify `dewarp.py`
- [x] Update imports: add CornerSet, default_corners
- [x] Update `__init__`:
  - [x] Change `self.points = []` to `self._corner_set = None` + `self._pending_points = []`
  - [x] Add `@property` for `self.points` (backward compat)
  - [x] Add `@property` for `self.corner_set`
- [x] Update `auto_detect_corners`:
  - [x] Store result in self._corner_set
  - [x] Remove None check (always succeeds now)
  - [x] Update status based on source ("auto" vs "fallback")
- [x] Update `reset_points`:
  - [x] Set self._corner_set = None and self._pending_points = []
- [x] Update click-to-add (creates CornerSet when 4th point added)
- [x] Update drag-to-adjust (updates CornerSet with source="manual")
- [x] All 132 tests still pass

### Prompt 9: Display Initial Corners on Image Load
- [x] Modify `load_image_from_path` method in `dewarp.py`
- [x] After image loaded:
  - [x] Get dimensions: height, width = self.image.shape[:2]
  - [x] Generate corners: self._corner_set = default_corners(width, height)
  - [x] Update display: display_on_canvas(), display_on_tab_canvas()
  - [x] Enable transform button
  - [x] Update status message
- [x] Auto-detect still works on top of fallback
- [x] Status messages are clear:
  - [x] Initial load: "Loaded {filename}. Corners placed at edges - adjust or click Auto."
  - [x] After auto-detect success: "Auto-detected 4 corners..."
  - [x] After auto-detect fallback: "Could not auto-detect. Using default corners..."
- [x] Transform button enabled (always have 4 corners)
- [x] Calculate dimensions called (for dimension fields)
- [x] All 132 tests pass

### Prompt 10: Track Manual Corner Adjustments
- [x] Locate `on_canvas_drag` in `dewarp.py`
- [x] When point dragged:
  - [x] Update corner_set with source="manual" (done in Prompt 8)
- [x] Locate `on_canvas_click`
- [x] Handle edge case: points < 4 (kept for safety after reset_points)
- [x] Update status after adjustment:
  - [x] After drag release: "Corner adjusted. Drag to adjust more or click Apply."
  - [x] After manual 4th point: "4 corners placed manually. Drag to adjust or click Apply."
- [x] Source tracking works:
  - [x] Load image → source="fallback"
  - [x] Auto detect → source="auto" (if detected)
  - [x] Drag corner → source="manual"
- [x] All 132 tests pass

---

## Phase 5: Testing & Cleanup

### Prompt 11: Add Integration Tests
- [x] Create `test/test_corner_integration.py`
- [x] Test complete flow:
  - [x] test_load_image_gets_fallback_corners (6 tests)
  - [x] test_auto_detect_updates_corners (5 tests)
  - [x] test_manual_adjustment_sets_source (5 tests)
  - [x] test_corners_always_valid_after_operations (4 tests)
- [x] Use real test images:
  - [x] Create synthetic document images programmatically
- [x] Test error resilience (4 tests):
  - [x] No exceptions propagate
  - [x] Fallback always available
- [x] Test source transitions (5 tests)
- [x] Run tests: `pytest test/test_corner_integration.py -v`
- [x] All 29 integration tests pass
- [x] Full suite: 161 tests pass (86 + 46 + 29)

### Prompt 12: Final Cleanup and Documentation
- [x] Run full test suite: `pytest test/ -v`
- [x] All 161 tests pass
- [x] Verification checks:
  - [x] Syntax compiles correctly
  - [x] All imports work
  - [x] Blank image → fallback corners
  - [x] Document image → auto detection
  - [x] Default corners inside bounds
- [x] Update CLAUDE.md:
  - [x] Mark feature complete
  - [x] Document CornerSet dataclass
  - [x] Document guaranteed 4-corners behavior
  - [x] Document source tracking workflow
  - [x] Update file structure
  - [x] Remove outdated centering issue
- [x] Code is clean (no debug prints added)
- [x] Imports verified working
- [x] Final sanity check passed

---

## Final Verification

- [x] All tests pass: `pytest test/ -v` (161 tests)
- [x] App syntax verified: `python -c "compile(...)"`
- [x] All imports work correctly
- [x] Blank image → fallback corners (verified)
- [x] Document image → auto detection (verified)
- [x] Default corners inside bounds (verified)
- [x] CLAUDE.md fully updated

---

## Files Created/Modified

### New Files
- [x] `lib/corner_set.py`
- [x] `test/test_corner_set.py`
- [x] `test/test_corner_detector_contract.py`
- [x] `test/test_corner_integration.py`

### Modified Files
- [x] `lib/__init__.py`
- [x] `lib/corner_detector.py`
- [x] `dewarp.py`
- [x] `CLAUDE.md`

---

## Notes

<!-- Add notes here as you work through the implementation -->

---

## Progress Log

| Date | Prompt | Status | Notes |
|------|--------|--------|-------|
| 2026-02-03 | 1 | Complete | CornerSet dataclass created with full validation |
| 2026-02-03 | 2 | Complete | 45 unit tests for CornerSet, all passing |
| 2026-02-03 | 3 | Complete | CornerSet exported from lib package |
| 2026-02-03 | 4 | Complete | default_corners() function with validation |
| 2026-02-03 | 5 | Complete | 41 tests for default_corners (86 total) |
| 2026-02-03 | 6 | Complete | CornerDetector returns CornerSet, never None |
| 2026-02-03 | 7 | Complete | 46 contract tests for CornerDetector |
| 2026-02-03 | 8 | Complete | GUI uses CornerSet internally with backward-compat properties |
| 2026-02-03 | 9 | Complete | Initial fallback corners displayed on image load |
| 2026-02-03 | 10 | Complete | Manual adjustments tracked with source="manual" + status updates |
| 2026-02-03 | 11 | Complete | 29 integration tests, 161 total tests passing |
| 2026-02-03 | 12 | Complete | Final cleanup, CLAUDE.md updated, all verified |
