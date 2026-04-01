"""Tests for transform_animation_predictor_output function."""
import pytest
import numpy as np

from src.animations.transform_animation_predictor_output import transform_animation_predictor_output


class TestTransformOutput:
    """Tests for animation predictor output transformation."""

    def test_translate_output(self, simple_svg_file):
        output = [1, 0, 0, 0, 0, 0, 0.5, 0.5, 0, 0, 0, 0]
        result = transform_animation_predictor_output(simple_svg_file, 0, output)
        assert result["type"] == "translate"
        assert result["to"] == "0 0"
        assert result["dur"] == 4
        assert result["fill"] == "freeze"

    def test_scale_output(self, simple_svg_file):
        output = [0, 1, 0, 0, 0, 0, 0, 0, 0.5, 0, 0, 0]
        result = transform_animation_predictor_output(simple_svg_file, 0, output)
        assert result["type"] == "scale"
        assert result["to"] == 1
        assert result["from_"] == 1.0  # 0.5 * 2

    def test_rotate_output(self, simple_svg_file):
        output = [0, 0, 1, 0, 0, 0, 0, 0, 0, 0.5, 0, 0]
        result = transform_animation_predictor_output(simple_svg_file, 0, output)
        assert result["type"] == "rotate"
        assert "0" in str(result["to"])  # ends at 0 degrees

    def test_skewX_output(self, simple_svg_file):
        output = [0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0.8, 0.5]
        result = transform_animation_predictor_output(simple_svg_file, 0, output)
        assert result["type"] == "skewX"
        assert result["to"] == 0

    def test_skewY_output(self, simple_svg_file):
        output = [0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0.3, 0.5]
        result = transform_animation_predictor_output(simple_svg_file, 0, output)
        assert result["type"] == "skewY"
        assert result["to"] == 0

    def test_fill_output(self, simple_svg_file):
        output = [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0]
        result = transform_animation_predictor_output(simple_svg_file, 0, output)
        assert result["type"] == "fill"
        assert result["to"].startswith("#")
        assert result["from_"].startswith("#")

    def test_opacity_output(self, simple_svg_file):
        output = [0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0]
        result = transform_animation_predictor_output(simple_svg_file, 0, output)
        assert result["type"] == "opacity"
        assert result["from_"] == 0

    def test_output_has_required_keys(self, simple_svg_file):
        output = [1, 0, 0, 0, 0, 0, 0.5, 0.5, 0, 0, 0, 0]
        result = transform_animation_predictor_output(simple_svg_file, 0, output)
        assert "type" in result
        assert "from_" in result
        assert "to" in result
        assert "dur" in result
        assert "begin" in result
        assert "fill" in result

    def test_default_begin_is_1(self, simple_svg_file):
        output = [1, 0, 0, 0, 0, 0, 0.5, 0.5, 0, 0, 0, 0]
        result = transform_animation_predictor_output(simple_svg_file, 0, output)
        assert result["begin"] == 1

    def test_default_dur_is_4(self, simple_svg_file):
        output = [1, 0, 0, 0, 0, 0, 0.5, 0.5, 0, 0, 0, 0]
        result = transform_animation_predictor_output(simple_svg_file, 0, output)
        assert result["dur"] == 4
