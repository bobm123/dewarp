# Dewarp Development Log

## Project Overview
Interactive perspective transform tool built with Python, OpenCV, and tkinter. Allows users to:
- Load an image
- Select 4 corner points by clicking
- Drag points to adjust positions
- Zoom in/out with mouse wheel (centered on cursor)
- Pan by dragging (both left-click after 4 points placed, and right-click)
- Specify output dimensions in millimeters with DPI setting
- Apply perspective transform using OpenCV
- Save the result

## Current Status
Working features:
- [x] Image loading
- [x] Point selection (4 corners)
- [x] Drag-and-drop point adjustment
- [x] Zoom functionality (mouse wheel, +/- buttons, Fit button)
- [x] Pan functionality (right-click drag and left-click drag after 4 points)
- [x] Millimeter-based dimensions with DPI conversion
- [x] Perspective transform application
- [x] Result display (properly centered and scaled)
- [x] Save with same file extension as input

## Outstanding Issue

**UNRESOLVED: Initial image display not properly centered/fitted**

### Problem Description
When an image is initially loaded, it does not display properly in the left canvas:
- The image appears to be cut off at the top
- User expects: entire image visible and centered with gray borders on all sides
- User observes: top portion of image is not visible
- The issue persists even after clicking "Fit" button

### What Was Attempted

Multiple attempts were made to fix the centering logic in the `display_on_canvas()` method (lines 242-290):

1. **Attempt 1-3**: Changed condition checking from `pan_offset == [0, 0]` to element-wise comparison
   - Result: No change

2. **Attempt 4**: Added `needs_initial_center` flag to track when centering should happen
   - File: `dewarp.py` lines 33, 179, 236, 265-271
   - Logic: Set flag to `True` on image load and "Fit" button press
   - Flag checked in `display_on_canvas()` to determine if centering needed
   - Result: User reported "still no change"

3. **Attempt 5**: Simplified and rewrote the image placement/cropping logic
   - Lines 273-289
   - Changed from complex offset calculations to direct dimension-based placement
   - Result: Unknown (user ended session)

### Technical Details

**Key Code Location**: `D:\Projects\dewarp\dewarp.py`

**Critical method**: `display_on_canvas()` (starts at line 242)

**Centering logic** (lines 265-271):
```python
# Center the image on initial load
if self.needs_initial_center:
    # Calculate centering offset
    center_x = (self.canvas_width - new_width) / 2
    center_y = (self.canvas_height - new_height) / 2
    self.pan_offset = [center_x, center_y]
    self.needs_initial_center = False
```

**Scaling logic** (lines 248-257):
```python
# Calculate base scale to fit canvas
scale_w = self.canvas_width / width
scale_h = self.canvas_height / height
self.base_scale_factor = min(scale_w, scale_h)

# Apply zoom
effective_scale = self.base_scale_factor * self.zoom_level

new_width = int(width * effective_scale)
new_height = int(height * effective_scale)
```

**Theory**: The `base_scale_factor = min(scale_w, scale_h)` should scale the image to fit entirely within the 900x700 canvas at zoom_level=1.0. The centering offset `(canvas_width - new_width) / 2` should be positive for both x and y, placing the image centered with gray borders. However, user reports top is still cut off.

**Canvas dimensions**: 900x700 pixels (defined at line 31-32)

### Possible Root Causes (Not Yet Investigated)

1. **Timing issue**: `display_on_canvas()` might be called multiple times during initialization, and the flag gets cleared before the actual display update
2. **Canvas not yet ready**: The tkinter canvas might not have its final dimensions when `display_on_canvas()` is first called
3. **Image dimensions issue**: There might be something about how the original image dimensions are being read
4. **Coordinate system mismatch**: The canvas coordinate system might not align with expectations
5. **Different file being executed**: User questioned whether edits are affecting the running code
6. **Linter/formatter interference**: System reminders showed file was modified by linter, possibly reverting changes

### Recommendations for Next Session

1. **Add debug output**: Insert print statements to verify:
   - Original image dimensions
   - Calculated scale factors
   - new_width and new_height values
   - pan_offset values when centering is applied
   - Whether `needs_initial_center` condition is being triggered

2. **Verify file location**: Confirm that the running script is actually `D:\Projects\dewarp\dewarp.py`

3. **Test with specific image**: Use a known image size to manually calculate expected values

4. **Simplify further**: Consider completely replacing the display logic with a simpler approach that:
   - Calculates scale to fit
   - Resizes image
   - Centers on canvas using PIL/ImageTk directly instead of numpy array manipulation

5. **Check for multiple calls**: Add a counter to see how many times `display_on_canvas()` is called on initial load

## File Structure

```
D:\Projects\dewarp\
|-- dewarp.py          # Main application (548 lines)
|-- README.md          # Documentation
`-- claude.md          # This file
```

## Project History

- Originally started in `D:\Projects\PythonImages\document-scanner` with CLI version
- Rebuilt from scratch as GUI application in different directory
- Renamed from "gui-scanner"/"Document Scanner" to "dewarp"/"Dewarp"
- Moved to `D:\Projects\dewarp` as final location

## Dependencies

```bash
pip install opencv-python numpy pillow
```

## Key Features Implemented

1. **Point Selection**: Click to add up to 4 corner points
2. **Point Adjustment**: Click and drag points to fine-tune position
3. **Zoom**:
   - Mouse wheel to zoom in/out (centered on cursor)
   - +/- buttons for controlled zoom
   - Fit button to reset to full view
4. **Pan**:
   - Right-click drag anywhere
   - Left-click drag when all 4 points placed
5. **Dimension Input**: Width/Height in mm with DPI setting (defaults: 210x297mm @ 300 DPI for A4)
6. **Visual Feedback**:
   - Numbered point markers (1-4)
   - Green lines connecting points
   - Cursor changes (cross, hand2, fleur)
7. **Side-by-Side View**: Original on left, transformed result on right
8. **Save**: Maintains input file format (jpg/png/bmp)

## Known Working Functionality

- Result image display (right pane) correctly scales and centers using similar logic in `display_result()` (lines 248-279)
- Zoom and pan work correctly once image is loaded (even if initially misaligned)
- Point selection and dragging work correctly
- Perspective transform works correctly
- All buttons and controls function as expected

## User Feedback Pattern

User consistently reported "nothing changed" or "still no change" after each attempted fix, suggesting:
- The changes aren't actually being applied to the running code, OR
- The issue is not where we think it is, OR
- There's a fundamental misunderstanding of what the user is seeing vs. what should happen

---

## Auto-Detect Corners Feature (feature/auto-detect-corners branch)

### Implementation
Added automatic corner detection to simplify the workflow:

**UI Changes**:
- Added "Auto" button between "Reset" and "Apply" buttons
- Button appears in both side-by-side and tabbed layouts (lines 348, 474)
- Added "Detect corners when loading" checkbox to Preferences dialog (line 954-959)
- Increased dialog height to 280px to accommodate new option (line 921)

**Algorithm** (lines 1758-1870):
1. **Preprocessing**: Convert to grayscale, apply Gaussian blur
2. **Edge Detection**: Improved adaptive Canny edge detection
   - Dark background (median < 100): Uses fixed thresholds (50, 150) for better book detection
   - Light background: Uses adaptive thresholds based on median
3. **Contour Finding**: Find and sort contours by area
4. **Primary Detection**: Look for 4-sided polygons with multiple epsilon tolerances
   - Tries epsilon factors: 0.02, 0.03, 0.04, 0.05, 0.06, 0.08, 0.1 to handle rounded corners
   - Area validation: 5-98% of image area
   - Checks top 20 largest contours
   - **Boundary filtering**: Skips contours where all corners are within 2% of image edges
5. **Boundary Handling**: For documents extending beyond edges:
   - Detect contours with 3-6 vertices near boundaries
   - Supplement with image corner points to complete quadrilateral
   - Helper method `_supplement_with_corners()` adds missing corners

**Key Features**:
- **Auto-detect on load**: Automatically runs when image is loaded (default: disabled)
- **Command line control**: Enable with `--auto-detect` flag
- **Preference control**: User can enable auto-detect in Preferences dialog
- **Improved thresholds**: Separate logic for dark vs light backgrounds
- **Multiple epsilon values**: Better handling of rounded corners
- Handles both light-on-dark (books on tables) and dark-on-light documents
- Gracefully handles partial documents (edges off-screen)
- Area validation (10-98% of image) to filter noise
- Automatic point ordering using existing `order_points()` method
- Manual "Auto" button available for re-detection

**Recent Improvements** (2025-11-18):
- Fixed detection for light documents on dark backgrounds
- Added dark/light background detection (median threshold at 100)
- Increased contour search to top 20 (from 15)
- Added multi-epsilon polygon approximation (0.02 to 0.1 in 7 steps)
- Lowered minimum area threshold to 5% (from 15%)
- Added fallback edge detection for low-edge-count scenarios
- More aggressive Canny parameters as fallback (30, 100 with aperture 5)
- **Boundary filtering** (lines 1814-1857): Skips contours that are essentially the image boundary
  - Calculates border threshold as 2% of smaller image dimension
  - Counts how many corners are within threshold of image edges
  - Skips only if ALL 4 corners are near edges (clear boundary artifact)
  - Preserves detection of scanned documents that touch 1-2 edges
  - Prevents false positives from edge detection finding the frame instead of the document
  - Successfully detects both books within larger scenes and edge-touching scanned pages
- Created debug_book_detection.py script for troubleshooting

**Known Limitations**:
- Requires good contrast between document and background
- May struggle with very busy backgrounds or multiple overlapping documents
- Rounded corners detected slightly inset from actual corners
- Falls back to manual mode with helpful message if detection fails

---

## Standard Page Sizes Feature (main branch)

### Implementation
Added standard page size selector for common document types:

**UI Changes**:
- Added "Page Size" dropdown above Width/Height fields (lines 417-424, 521-524)
- Dropdown appears in both side-by-side and tabbed layouts
- Contains: Custom, US Letter, US Legal, A4, A5, Post-it Note (3x3 and 3x5)

**Page Sizes Dictionary** (lines 196-205):
```python
PAGE_SIZES = {
    "Custom": None,
    "US Letter": (215.9, 279.4),  # mm
    "US Legal": (215.9, 355.6),
    "A4": (210.0, 297.0),
    "A5": (148.0, 210.0),
    "Post-it Note (3x3)": (76.2, 76.2),
    "Post-it Note (3x5)": (76.2, 127.0),
}
```

**Handler Method** (lines 593-629):
- `on_page_size_changed()`: Converts page size from mm to current units
- Updates width/height fields automatically
- Marks dimensions as manually set
- Manual dimension edits reset selector to "Custom"

**Key Features**:
- Instant conversion to current units (mm/inches/pixels)
- DPI-aware for pixel conversions
- Two-way binding: page size selector <-> dimension fields
- Common document sizes for scanning workflows

---

## Rotate Hotkeys Feature (main branch)

### Implementation
Added keyboard shortcuts for quick image rotation:

**Keyboard Bindings** (lines 340-343):
- `R` or `r`: Rotate clockwise (90 degrees)
- `L` or `l`: Rotate counter-clockwise (90 degrees)
- Bound at root window level

**Focus Tracking** (lines 291-292):
- Added `self.focused_canvas` variable to track cursor position
- Set to "left" or "right" based on which canvas has cursor
- Set to None when cursor leaves canvas

**Enter/Leave Event Bindings**:
- Side-by-side layout (lines 386-387, 407-408)
- Tabbed layout (lines 492-493, 501-502)
- All four canvases track cursor entry/exit

**Handler Methods** (lines 737-749):
- `on_key_rotate_right()`: Dispatches to rotate_original() or rotate_result() based on focused_canvas
- `on_key_rotate_left()`: Dispatches to rotate_original() or rotate_result() based on focused_canvas

**Key Features**:
- Context-aware: Operates on canvas under cursor
- Works in both side-by-side and tabbed layouts
- Case-insensitive (R/r and L/l both work)
- Non-destructive: Uses existing rotate functions
- Fast workflow: No need to open context menu

---

## Documentation Guidelines

**IMPORTANT: Character Encoding Rules**
- Use ONLY ASCII characters in all documentation files (.md, .txt, etc.)
- Avoid Unicode special characters (examples shown as descriptions):
  - Multiplication sign (U+00D7)
  - Right arrow (U+2192)
  - Check marks (U+2713, U+2705)
  - X marks (U+2717)
  - Bullet points (U+2022)
  - Em dash (U+2014)
  - Box drawing characters (U+251C, U+2500, etc.)
- Use ASCII alternatives:
  - Instead of multiplication sign use: x or *
  - Instead of right arrow use: ->
  - Instead of check marks use: [x] or (done)
  - Instead of X marks use: [ ] or (not done)
  - Instead of bullet points use: - or * (lists)
  - Instead of em dash use: -- or -
  - Instead of smart quotes use: " (straight quotes)
  - Instead of box drawing use: |-- and `--
- This prevents encoding issues when viewing files in different editors/terminals
- Configuration files (.editorconfig) and tools (check_ascii.py) enforce this

---

## Backlog (noted 2026-07-12, feature/book-spline)

UX ideas deferred while focusing on dewarp performance:

- Marquee region-of-interest select in QUAD mode too (Book Page mode
  already uses it): drag a box first, corner detection then runs only
  inside the selection - helps busy scenes and multi-document photos.
- Draggable ROI corners to adjust the selection after drawing it.
- Cursor feedback when hovering Book Page handles (hand vs cross).
- Debounced live preview DURING handle drags (currently on release).

---

**Last Updated**: 2026-07-12
**Status**: Active - Book Page spline mode on feature/book-spline
