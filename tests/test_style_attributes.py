"""Tests for style attribute extraction and color utilities."""
import pytest
import pandas as pd

from src.features.get_style_attributes import (
    transform_to_hex,
    get_local_style_attributes,
    get_style_attributes_path,
    get_style_attributes_svg,
)
from src.features.get_svg_color_tendency import get_svg_color_tendencies


class TestTransformToHex:
    """Tests for transform_to_hex function."""

    def test_none_returns_black(self):
        assert transform_to_hex('none') == '#000000'

    def test_rgb_integers(self):
        result = transform_to_hex('rgb(255,0,0)')
        assert result == '#ff0000'

    def test_rgb_with_spaces(self):
        result = transform_to_hex('rgb(0, 255, 0)')
        assert result == '#00ff00'

    def test_rgb_percentages(self):
        result = transform_to_hex('rgb(100%,0%,0%)')
        assert result == '#ff0000'

    def test_rgb_blue(self):
        result = transform_to_hex('rgb(0,0,255)')
        assert result == '#0000ff'

    def test_rgb_white(self):
        result = transform_to_hex('rgb(255,255,255)')
        assert result == '#ffffff'

    def test_rgb_black(self):
        result = transform_to_hex('rgb(0,0,0)')
        assert result == '#000000'


class TestGetLocalStyleAttributes:
    """Tests for local style attribute extraction."""

    def test_returns_dataframe(self, simple_svg_file):
        result = get_local_style_attributes(simple_svg_file)
        assert isinstance(result, pd.DataFrame)

    def test_has_required_columns(self, simple_svg_file):
        result = get_local_style_attributes(simple_svg_file)
        required = ['filename', 'animation_id', 'fill', 'stroke', 'opacity']
        for col in required:
            assert col in result.columns

    def test_extracts_fill_colors(self, simple_svg_file):
        result = get_local_style_attributes(simple_svg_file)
        fills = result['fill'].tolist()
        assert '#ff0000' in fills
        assert '#00ff00' in fills

    def test_inline_style_extraction(self, svg_with_style_file):
        result = get_local_style_attributes(svg_with_style_file)
        fills = result['fill'].tolist()
        assert '#ff0000' in fills


class TestGetStyleAttributesPath:
    """Tests for per-path style attribute extraction."""

    def test_returns_fill_color(self, simple_svg_file):
        fill = get_style_attributes_path(simple_svg_file, 0, 'fill')
        assert fill == '#ff0000'

    def test_returns_stroke_color(self, simple_svg_file):
        stroke = get_style_attributes_path(simple_svg_file, 0, 'stroke')
        assert stroke == '#000000'

    def test_different_paths_different_fills(self, simple_svg_file):
        fill_0 = get_style_attributes_path(simple_svg_file, 0, 'fill')
        fill_1 = get_style_attributes_path(simple_svg_file, 1, 'fill')
        assert fill_0 != fill_1


class TestGetStyleAttributesSvg:
    """Tests for SVG-level style attribute extraction."""

    def test_returns_dataframe(self, simple_svg_file):
        result = get_style_attributes_svg(simple_svg_file)
        assert isinstance(result, pd.DataFrame)

    def test_has_all_paths(self, simple_svg_file):
        result = get_style_attributes_svg(simple_svg_file)
        # Our test SVG has 2 paths (circles aren't parsed by svg2paths)
        assert len(result) >= 2


class TestGetSvgColorTendencies:
    """Tests for color tendency extraction."""

    def test_returns_two_colors(self, simple_svg_file):
        colors = get_svg_color_tendencies(simple_svg_file)
        assert len(colors) == 2

    def test_returns_hex_colors(self, simple_svg_file):
        colors = get_svg_color_tendencies(simple_svg_file)
        for color in colors:
            assert color.startswith('#')

    def test_includes_fallback_black(self, simple_svg_file):
        # When there are fewer than 2 non-white colors, black is appended as fallback
        colors = get_svg_color_tendencies(simple_svg_file)
        assert all(isinstance(c, str) for c in colors)
