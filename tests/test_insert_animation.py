"""Tests for SVG animation insertion functions."""
import pytest
from xml.dom import minidom

from src.animations.insert_animation import (
    svg_to_doc,
    create_animation_statement,
    insert_animation,
    create_opacity_pre_animation_dicts,
    _create_animate_transform_statement,
    _create_animate_statement,
)


class TestSvgToDoc:
    """Tests for svg_to_doc function."""

    def test_returns_minidom_document(self, simple_svg_file):
        doc = svg_to_doc(simple_svg_file)
        assert isinstance(doc, minidom.Document)

    def test_parsed_doc_has_svg_element(self, simple_svg_file):
        doc = svg_to_doc(simple_svg_file)
        svg_elements = doc.getElementsByTagName('svg')
        assert len(svg_elements) == 1

    def test_parsed_doc_has_paths(self, simple_svg_file):
        doc = svg_to_doc(simple_svg_file)
        paths = doc.getElementsByTagName('path')
        assert len(paths) >= 1


class TestCreateAnimationStatement:
    """Tests for create_animation_statement function."""

    def test_translate_statement(self):
        d = {"type": "translate", "begin": 1, "dur": 4, "from_": "10 20", "to": "0 0", "fill": "freeze"}
        result = create_animation_statement(d)
        assert "animateTransform" in result
        assert 'type = "translate"' in result
        assert 'begin = "1"' in result

    def test_scale_statement(self):
        d = {"type": "scale", "begin": 1, "dur": 4, "from_": 0.5, "to": 1, "fill": "freeze"}
        result = create_animation_statement(d)
        assert "animateTransform" in result
        assert 'type = "scale"' in result

    def test_rotate_statement(self):
        d = {"type": "rotate", "begin": 1, "dur": 4, "from_": "90 50 50", "to": "0 50 50", "fill": "freeze"}
        result = create_animation_statement(d)
        assert "animateTransform" in result
        assert 'type = "rotate"' in result

    def test_skewX_statement(self):
        d = {"type": "skewX", "begin": 1, "dur": 4, "from_": 10, "to": 0, "fill": "freeze"}
        result = create_animation_statement(d)
        assert "animateTransform" in result
        assert 'type = "skewX"' in result

    def test_skewY_statement(self):
        d = {"type": "skewY", "begin": 1, "dur": 4, "from_": 10, "to": 0, "fill": "freeze"}
        result = create_animation_statement(d)
        assert "animateTransform" in result

    def test_fill_statement(self):
        d = {"type": "fill", "begin": 1, "dur": 2, "from_": "#ff0000", "to": "#00ff00", "fill": "freeze"}
        result = create_animation_statement(d)
        assert "animate " in result
        assert 'attributeName = "fill"' in result

    def test_opacity_statement(self):
        d = {"type": "opacity", "begin": 0, "dur": 1, "from_": 0, "to": 1, "fill": "remove"}
        result = create_animation_statement(d)
        assert "animate " in result
        assert 'attributeName = "opacity"' in result


class TestCreateAnimateTransformStatement:
    """Tests for _create_animate_transform_statement."""

    def test_contains_required_attributes(self):
        d = {"type": "translate", "begin": 1, "dur": 4, "from_": "10 20", "to": "0 0", "fill": "freeze"}
        result = _create_animate_transform_statement(d)
        assert 'attributeName = "transform"' in result
        assert 'attributeType = "XML"' in result
        assert 'dur = "4"' in result
        assert 'fill = "freeze"' in result


class TestCreateAnimateStatement:
    """Tests for _create_animate_statement."""

    def test_contains_required_attributes(self):
        d = {"type": "opacity", "begin": 0, "dur": 1, "from_": 0, "to": 1, "fill": "remove"}
        result = _create_animate_statement(d)
        assert 'attributeName = "opacity"' in result
        assert 'fill = "remove"' in result


class TestInsertAnimation:
    """Tests for insert_animation function."""

    def test_inserts_animation_element(self, simple_svg_file):
        doc = svg_to_doc(simple_svg_file)
        animation = 'animateTransform attributeName = "transform" type = "translate" begin = "1" dur = "4" from = "10 20" to = "0 0" fill = "freeze"'
        doc = insert_animation(doc, 0, animation)
        xml_str = doc.toxml()
        assert "animateTransform" in xml_str

    def test_inserts_pre_animations(self, simple_svg_file):
        doc = svg_to_doc(simple_svg_file)
        animation = 'animateTransform attributeName = "transform" type = "translate" begin = "1" dur = "4" from = "10 20" to = "0 0" fill = "freeze"'
        pre = ['animate attributeName = "opacity" begin = "0" dur = "1" from = "0" to = "0" fill = "remove"']
        doc = insert_animation(doc, 0, animation, pre)
        xml_str = doc.toxml()
        assert "opacity" in xml_str

    def test_returns_document(self, simple_svg_file):
        doc = svg_to_doc(simple_svg_file)
        animation = 'animateTransform attributeName = "transform" type = "translate" begin = "1" dur = "4" from = "10 20" to = "0 0" fill = "freeze"'
        result = insert_animation(doc, 0, animation)
        assert isinstance(result, minidom.Document)


class TestCreateOpacityPreAnimationDicts:
    """Tests for create_opacity_pre_animation_dicts function."""

    def test_returns_two_dicts(self):
        d = {"begin": 1, "dur": 4}
        d1, d2 = create_opacity_pre_animation_dicts(d)
        assert isinstance(d1, dict)
        assert isinstance(d2, dict)

    def test_first_dict_hides_element(self):
        d = {"begin": 1, "dur": 4}
        d1, d2 = create_opacity_pre_animation_dicts(d)
        assert d1["type"] == "opacity"
        assert d1["from_"] == "0"
        assert d1["to"] == "0"
        assert d1["begin"] == "0"

    def test_second_dict_fades_in(self):
        d = {"begin": 1, "dur": 4}
        d1, d2 = create_opacity_pre_animation_dicts(d)
        assert d2["type"] == "opacity"
        assert d2["from_"] == "0"
        assert d2["to"] == "1"
        assert d2["begin"] == 1

    def test_second_dict_dur_is_half_second(self):
        d = {"begin": 2, "dur": 4}
        _, d2 = create_opacity_pre_animation_dicts(d)
        assert d2["dur"] == "0.5"
