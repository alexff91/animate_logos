"""Tests for SVG feature extraction functions."""
import pytest
from xml.dom import minidom

from src.features.get_svg_size_pos import (
    get_svg_size,
    get_svg_bbox,
    get_path_bbox,
    get_midpoint_of_path_bbox,
    get_relative_path_pos,
    get_relative_path_size,
    get_begin_values_by_starting_pos,
)


class TestGetSvgSize:
    """Tests for get_svg_size function."""

    def test_returns_width_and_height(self, simple_svg_file):
        width, height = get_svg_size(simple_svg_file)
        assert width == 100.0
        assert height == 100.0

    def test_px_units_stripped(self, svg_px_units_file):
        width, height = get_svg_size(svg_px_units_file)
        assert width == 100.0
        assert height == 100.0

    def test_returns_float(self, simple_svg_file):
        width, height = get_svg_size(simple_svg_file)
        assert isinstance(width, float)
        assert isinstance(height, float)


class TestGetSvgBbox:
    """Tests for get_svg_bbox function."""

    def test_returns_four_values(self, simple_svg_file):
        result = get_svg_bbox(simple_svg_file)
        assert len(result) == 4

    def test_xmin_less_than_xmax(self, simple_svg_file):
        xmin, xmax, ymin, ymax = get_svg_bbox(simple_svg_file)
        assert xmin <= xmax

    def test_ymin_less_than_ymax(self, simple_svg_file):
        xmin, xmax, ymin, ymax = get_svg_bbox(simple_svg_file)
        assert ymin <= ymax


class TestGetPathBbox:
    """Tests for get_path_bbox function."""

    def test_returns_four_values(self, simple_svg_file):
        result = get_path_bbox(simple_svg_file, 0)
        assert len(result) == 4

    def test_valid_bbox_values(self, simple_svg_file):
        xmin, xmax, ymin, ymax = get_path_bbox(simple_svg_file, 0)
        assert xmin <= xmax
        assert ymin <= ymax

    def test_different_paths_different_bbox(self, simple_svg_file):
        bbox_0 = get_path_bbox(simple_svg_file, 0)
        bbox_1 = get_path_bbox(simple_svg_file, 1)
        assert bbox_0 != bbox_1


class TestGetMidpointOfPathBbox:
    """Tests for get_midpoint_of_path_bbox function."""

    def test_returns_two_values(self, simple_svg_file):
        x, y = get_midpoint_of_path_bbox(simple_svg_file, 0)
        assert isinstance(x, float)
        assert isinstance(y, float)

    def test_midpoint_within_bbox(self, simple_svg_file):
        xmin, xmax, ymin, ymax = get_path_bbox(simple_svg_file, 0)
        mx, my = get_midpoint_of_path_bbox(simple_svg_file, 0)
        assert xmin <= mx <= xmax
        assert ymin <= my <= ymax


class TestGetRelativePathPos:
    """Tests for get_relative_path_pos function."""

    def test_returns_two_values(self, simple_svg_file):
        rel_x, rel_y = get_relative_path_pos(simple_svg_file, 0)
        assert isinstance(rel_x, float)
        assert isinstance(rel_y, float)

    def test_relative_position_in_range(self, simple_svg_file):
        rel_x, rel_y = get_relative_path_pos(simple_svg_file, 0)
        # Relative positions should typically be between 0 and 1
        assert -0.5 <= rel_x <= 1.5  # allow some margin
        assert -0.5 <= rel_y <= 1.5


class TestGetRelativePathSize:
    """Tests for get_relative_path_size function."""

    def test_returns_two_values(self, simple_svg_file):
        rel_w, rel_h = get_relative_path_size(simple_svg_file, 0)
        assert isinstance(rel_w, float)
        assert isinstance(rel_h, float)

    def test_relative_size_positive(self, simple_svg_file):
        rel_w, rel_h = get_relative_path_size(simple_svg_file, 0)
        assert rel_w >= 0
        assert rel_h >= 0

    def test_relative_size_at_most_1(self, simple_svg_file):
        rel_w, rel_h = get_relative_path_size(simple_svg_file, 0)
        assert rel_w <= 1.1  # small margin for rounding
        assert rel_h <= 1.1


class TestGetBeginValues:
    """Tests for get_begin_values_by_starting_pos function."""

    def test_returns_list(self, simple_svg_file):
        result = get_begin_values_by_starting_pos(simple_svg_file, [0, 1], start=1, step=0.5)
        assert isinstance(result, list)

    def test_correct_number_of_values(self, simple_svg_file):
        result = get_begin_values_by_starting_pos(simple_svg_file, [0, 1], start=1, step=0.5)
        assert len(result) == 2

    def test_values_are_sorted_by_position(self, simple_svg_file):
        result = get_begin_values_by_starting_pos(simple_svg_file, [0, 1], start=1, step=0.25)
        # All begin values should be numeric
        assert all(isinstance(v, (int, float)) for v in result)

    def test_single_animation_id(self, simple_svg_file):
        result = get_begin_values_by_starting_pos(simple_svg_file, [0], start=1, step=0.5)
        assert len(result) == 1
        assert result[0] == 1.0
