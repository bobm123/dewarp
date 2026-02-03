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
- [ ] Add tests to `test/test_corner_set.py`
- [ ] Test valid cases:
  - [ ] Returns exactly 4 points
  - [ ] source == "fallback"
  - [ ] confidence == None
  - [ ] All points strictly inside bounds
  - [ ] Symmetric placement
  - [ ] Custom inset_ratio works
- [ ] Test various image dimensions:
  - [ ] Small (100x100)
  - [ ] Large (4000x3000)
  - [ ] Wide (1920x1080)
  - [ ] Tall (1080x1920)
  - [ ] Square (1000x1000)
- [ ] Test validation failures:
  - [ ] Zero width or height
  - [ ] Negative dimensions
  - [ ] inset_ratio = 0
  - [ ] inset_ratio >= 0.5
- [ ] Test geometry invariants:
  - [ ] TL.x == BL.x
  - [ ] TR.x == BR.x
  - [ ] TL.y == TR.y
  - [ ] BL.y == BR.y
- [ ] Run tests: `pytest test/test_corner_set.py -v`
- [ ] All tests pass

---

## Phase 3: Update CornerDetector Contract

### Prompt 6: Update CornerDetector to Return CornerSet
- [ ] Modify `lib/corner_detector.py`
- [ ] Add imports: CornerSet, default_corners
- [ ] Update `detect()` method:
  - [ ] Change return type to CornerSet
  - [ ] On success: return CornerSet(points, source="auto")
  - [ ] On failure: return default_corners(width, height)
  - [ ] Never return None
  - [ ] Catch all exceptions internally
- [ ] Update docstring
- [ ] Add image validation:
  - [ ] None image raises ValueError
  - [ ] Invalid shape raises ValueError
- [ ] Verify: `python -c "from lib import CornerDetector; print(CornerDetector)"`

### Prompt 7: Add CornerDetector Contract Tests
- [ ] Create `test/test_corner_detector_contract.py`
- [ ] Create helper to generate synthetic test images:
  - [ ] White rectangle on black background
  - [ ] Blank white image
  - [ ] Blank black image
  - [ ] Random noise image
- [ ] Contract tests (must pass for ANY image):
  - [ ] Always returns CornerSet instance
  - [ ] Always returns exactly 4 points
  - [ ] All points inside image bounds
  - [ ] source is "auto" or "fallback"
- [ ] Fallback behavior tests:
  - [ ] Blank image gets fallback
  - [ ] Noise image gets fallback
  - [ ] Fallback geometry is valid
- [ ] Auto-detection tests:
  - [ ] Clear document gets source="auto"
  - [ ] Detected corners are reasonable
- [ ] Exception handling tests:
  - [ ] None input raises ValueError
  - [ ] Internal errors return fallback
- [ ] Use pytest fixtures
- [ ] Run tests: `pytest test/test_corner_detector_contract.py -v`
- [ ] All tests pass

---

## Phase 4: GUI Integration

### Prompt 8: Update GUI to Store CornerSet
- [ ] Modify `dewarp.py`
- [ ] Update imports: add CornerSet, default_corners
- [ ] Update `__init__`:
  - [ ] Change `self.points = []` to `self.corner_set = None`
  - [ ] Add `@property` for `self.points` (backward compat)
- [ ] Update `auto_detect_corners`:
  - [ ] Store result in self.corner_set
  - [ ] Remove None check (always succeeds now)
  - [ ] Update status based on source
- [ ] Update `reset_points`:
  - [ ] Set self.corner_set = None
- [ ] Manual test:
  - [ ] App starts without errors
  - [ ] Load image works
  - [ ] Auto button works
  - [ ] Manual clicking works

### Prompt 9: Display Initial Corners on Image Load
- [ ] Modify `load_image` method in `dewarp.py`
- [ ] After image loaded:
  - [ ] Get dimensions: height, width = self.image.shape[:2]
  - [ ] Generate corners: self.corner_set = default_corners(width, height)
  - [ ] Update display: display_on_canvas(), display_on_tab_canvas()
  - [ ] Enable transform button
  - [ ] Update status message
- [ ] Auto-detect still works on top of fallback
- [ ] Status messages are clear:
  - [ ] Initial load message
  - [ ] After auto-detect success
  - [ ] After auto-detect fallback
- [ ] Transform button enabled (always have 4 corners)
- [ ] Manual test:
  - [ ] Load any image
  - [ ] Corners appear immediately
  - [ ] Can drag corners
  - [ ] Can apply transform

### Prompt 10: Track Manual Corner Adjustments
- [ ] Locate `on_canvas_drag` in `dewarp.py`
- [ ] When point dragged:
  - [ ] Update corner_set with source="manual"
- [ ] Locate `on_canvas_click`
- [ ] Handle edge case: points < 4 (shouldn't happen)
- [ ] Update status after adjustment
- [ ] Source tracking works:
  - [ ] Load image → source="fallback"
  - [ ] Auto detect → source="auto" (if detected)
  - [ ] Drag corner → source="manual"
- [ ] Manual test full flow

---

## Phase 5: Testing & Cleanup

### Prompt 11: Add Integration Tests
- [ ] Create `test/test_corner_integration.py`
- [ ] Test complete flow:
  - [ ] test_load_image_gets_fallback_corners
  - [ ] test_auto_detect_updates_corners
  - [ ] test_manual_adjustment_sets_source
  - [ ] test_corners_always_valid_after_operations
- [ ] Use real test images:
  - [ ] Use existing test/test-scaled.jpg or
  - [ ] Create synthetic document image
- [ ] Test error resilience:
  - [ ] No exceptions propagate
  - [ ] Fallback always available
- [ ] Run tests: `pytest test/test_corner_integration.py -v`
- [ ] All tests pass

### Prompt 12: Final Cleanup and Documentation
- [ ] Run full test suite: `pytest test/ -v`
- [ ] All tests pass
- [ ] Manual verification:
  - [ ] Load image → corners appear
  - [ ] Auto → corners update
  - [ ] Drag → smooth operation
  - [ ] Apply → transform works
  - [ ] Status messages clear
- [ ] Update CLAUDE.md:
  - [ ] Mark feature complete
  - [ ] Document CornerSet
  - [ ] Document guaranteed 4-corners
  - [ ] Remove outdated info
- [ ] Clean up code:
  - [ ] Remove debug print statements
  - [ ] Check logging levels
  - [ ] Remove temp test code
- [ ] Verify imports clean
- [ ] Final sanity check:
  - [ ] `python dewarp.py` starts
  - [ ] Test various images
  - [ ] Test success and failure cases

---

## Final Verification

- [ ] All tests pass: `pytest test/ -v`
- [ ] App runs without errors: `python dewarp.py`
- [ ] Load any image → 4 corners appear immediately
- [ ] Auto-detect works (success or graceful fallback)
- [ ] Manual adjustment works
- [ ] Transform produces correct output
- [ ] Status messages are helpful
- [ ] No regressions in existing features

---

## Files Created/Modified

### New Files
- [x] `lib/corner_set.py`
- [x] `test/test_corner_set.py`
- [ ] `test/test_corner_detector_contract.py`
- [ ] `test/test_corner_integration.py`

### Modified Files
- [x] `lib/__init__.py`
- [ ] `lib/corner_detector.py`
- [ ] `dewarp.py`
- [ ] `CLAUDE.md`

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
| | 5 | Not Started | |
| | 6 | Not Started | |
| | 7 | Not Started | |
| | 8 | Not Started | |
| | 9 | Not Started | |
| | 10 | Not Started | |
| | 11 | Not Started | |
| | 12 | Not Started | |
