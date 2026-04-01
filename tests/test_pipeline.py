"""Tests for the Logo pipeline class."""
import pytest
from xml.dom import minidom

from src.pipeline import Logo


class TestLogoInit:
    """Tests for Logo initialization."""

    def test_creates_logo(self, simple_svg_file):
        logo = Logo(data_dir=simple_svg_file)
        assert logo.data_dir == simple_svg_file

    def test_parses_document(self, simple_svg_file):
        logo = Logo(data_dir=simple_svg_file)
        assert isinstance(logo.parsed_doc, minidom.Document)

    def test_counts_paths(self, simple_svg_file):
        logo = Logo(data_dir=simple_svg_file)
        # 2 paths + 1 circle = 3 elements
        assert logo.nr_paths == 3

    def test_creates_animation_ids(self, simple_svg_file):
        logo = Logo(data_dir=simple_svg_file)
        assert logo.animation_ids == [0, 1, 2]

    def test_gets_dimensions(self, simple_svg_file):
        logo = Logo(data_dir=simple_svg_file)
        assert logo.width == 100.0
        assert logo.height == 100.0


class TestStoreSvgElements:
    """Tests for _store_svg_elements static method."""

    def test_finds_paths(self, simple_svg_file):
        doc = minidom.parse(simple_svg_file)
        elements = Logo._store_svg_elements(doc)
        # 2 paths + 1 circle
        assert len(elements) == 3

    def test_finds_circle(self, simple_svg_file):
        doc = minidom.parse(simple_svg_file)
        elements = Logo._store_svg_elements(doc)
        tag_names = [e.tagName for e in elements]
        assert 'circle' in tag_names

    def test_finds_path(self, simple_svg_file):
        doc = minidom.parse(simple_svg_file)
        elements = Logo._store_svg_elements(doc)
        tag_names = [e.tagName for e in elements]
        assert 'path' in tag_names


class TestPreprocess:
    """Tests for Logo preprocessing."""

    def test_preprocess_adds_animation_ids(self, simple_svg_file):
        logo = Logo(data_dir=simple_svg_file)
        logo.preprocess()
        # After preprocessing, data_dir should change
        assert 'preprocessed' in logo.data_dir

    def test_preprocess_creates_new_file(self, simple_svg_file):
        import os
        logo = Logo(data_dir=simple_svg_file)
        logo.preprocess()
        assert os.path.exists(logo.data_dir)

    def test_preprocess_expands_viewbox(self, simple_svg_file):
        logo = Logo(data_dir=simple_svg_file)
        original_doc = minidom.parse(simple_svg_file)
        original_viewbox = original_doc.getElementsByTagName('svg')[0].getAttribute('viewBox')

        logo.preprocess(percent=50)
        new_doc = minidom.parse(logo.data_dir)
        new_viewbox = new_doc.getElementsByTagName('svg')[0].getAttribute('viewBox')

        assert new_viewbox != original_viewbox

    def test_preprocess_idempotent(self, simple_svg_file):
        logo = Logo(data_dir=simple_svg_file)
        logo.preprocess()
        first_dir = logo.data_dir
        logo.preprocess()  # Should not re-process
        assert logo.data_dir == first_dir

    def test_preprocess_no_viewbox(self, svg_no_viewbox_file):
        logo = Logo(data_dir=svg_no_viewbox_file)
        logo.preprocess()
        assert 'preprocessed' in logo.data_dir


class TestDecomposeSvg:
    """Tests for SVG decomposition."""

    def test_decompose_returns_list(self, simple_svg_file):
        logo = Logo(data_dir=simple_svg_file)
        result = logo.decompose_svg()
        assert isinstance(result, list)

    def test_decompose_one_per_element(self, simple_svg_file):
        logo = Logo(data_dir=simple_svg_file)
        result = logo.decompose_svg()
        assert len(result) == logo.nr_paths

    def test_decomposed_docs_are_valid_xml(self, simple_svg_file):
        logo = Logo(data_dir=simple_svg_file)
        result = logo.decompose_svg()
        for doc_xml in result:
            # Should be parseable XML
            parsed = minidom.parseString(doc_xml)
            assert parsed is not None


class TestPrintLogoInformation:
    """Tests for logo info printing."""

    def test_print_does_not_raise(self, simple_svg_file, capsys):
        logo = Logo(data_dir=simple_svg_file)
        logo.print_logo_information()
        captured = capsys.readouterr()
        assert 'Logo Information' in captured.out
        assert str(logo.nr_paths) in captured.out
