"""
CornerSet - Data structure for document corner points with source tracking.

This module provides the CornerSet dataclass that represents four corner points
defining a quadrilateral region, along with metadata about how the corners
were determined (auto-detection, fallback, or manual adjustment).
"""

from dataclasses import dataclass
from typing import Literal, Optional
import numbers


@dataclass
class CornerSet:
    """
    Represents four corner points defining a document quadrilateral.

    Points are ordered clockwise starting from top-left:
        [0] top-left     (TL)
        [1] top-right    (TR)
        [2] bottom-right (BR)
        [3] bottom-left  (BL)

    Attributes:
        points: List of exactly 4 (x, y) coordinate tuples.
        source: Origin of the corner positions:
            - "auto": Corners detected automatically from image content
            - "fallback": Default corners placed near image edges
            - "manual": Corners adjusted by user interaction
        confidence: Optional quality metric (0.0 to 1.0) for auto-detection.
            Only meaningful when source="auto". Should be None otherwise.

    Example:
        >>> corners = CornerSet(
        ...     points=[(10, 10), (90, 10), (90, 90), (10, 90)],
        ...     source="fallback",
        ...     confidence=None
        ... )
    """

    points: list[tuple[float, float]]
    source: Literal["auto", "fallback", "manual"]
    confidence: Optional[float] = None

    def __post_init__(self):
        """Validate the CornerSet after initialization."""
        self._validate_points()
        self._validate_source()
        self._validate_confidence()

    def _validate_points(self):
        """Validate that points contains exactly 4 valid coordinate tuples."""
        if not isinstance(self.points, list):
            raise ValueError(
                f"points must be a list, got {type(self.points).__name__}"
            )

        if len(self.points) != 4:
            raise ValueError(
                f"points must contain exactly 4 elements, got {len(self.points)}"
            )

        for i, point in enumerate(self.points):
            # Check it's a tuple or list with 2 elements
            if not isinstance(point, (tuple, list)):
                raise ValueError(
                    f"Point {i} must be a tuple or list, got {type(point).__name__}"
                )

            if len(point) != 2:
                raise ValueError(
                    f"Point {i} must have exactly 2 coordinates, got {len(point)}"
                )

            # Check both coordinates are numeric
            x, y = point
            if not isinstance(x, numbers.Real):
                raise ValueError(
                    f"Point {i} x-coordinate must be numeric, got {type(x).__name__}"
                )
            if not isinstance(y, numbers.Real):
                raise ValueError(
                    f"Point {i} y-coordinate must be numeric, got {type(y).__name__}"
                )

        # Convert all points to tuples of floats for consistency
        self.points = [(float(x), float(y)) for x, y in self.points]

    def _validate_source(self):
        """Validate that source is one of the allowed values."""
        valid_sources = ("auto", "fallback", "manual")
        if self.source not in valid_sources:
            raise ValueError(
                f"source must be one of {valid_sources}, got '{self.source}'"
            )

    def _validate_confidence(self):
        """Validate that confidence is None or a float between 0.0 and 1.0."""
        if self.confidence is None:
            return

        if not isinstance(self.confidence, numbers.Real):
            raise ValueError(
                f"confidence must be a number or None, got {type(self.confidence).__name__}"
            )

        if not (0.0 <= self.confidence <= 1.0):
            raise ValueError(
                f"confidence must be between 0.0 and 1.0, got {self.confidence}"
            )

        # Convert to float for consistency
        self.confidence = float(self.confidence)

    @classmethod
    def from_list(
        cls,
        points: list,
        source: str,
        confidence: Optional[float] = None
    ) -> "CornerSet":
        """
        Create a CornerSet from a plain list of coordinate pairs.

        This is a convenience factory method that accepts various input formats
        and normalizes them into a proper CornerSet.

        Args:
            points: List of 4 coordinate pairs. Each pair can be a tuple, list,
                or any sequence of two numeric values.
            source: One of "auto", "fallback", or "manual".
            confidence: Optional confidence score (0.0 to 1.0) for auto-detection.

        Returns:
            A new CornerSet instance.

        Raises:
            ValueError: If inputs fail validation.

        Example:
            >>> cs = CornerSet.from_list(
            ...     [[0, 0], [100, 0], [100, 100], [0, 100]],
            ...     source="manual"
            ... )
        """
        # Convert each point to a tuple
        normalized_points = [tuple(p) for p in points]
        return cls(points=normalized_points, source=source, confidence=confidence)
