import os
import pytest
import tempfile
from xml.dom import minidom


@pytest.fixture
def simple_svg_content():
    """Minimal valid SVG with paths for testing."""
    return '''<?xml version="1.0" encoding="utf-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100">
  <path d="M10 10 L90 10 L90 90 Z" fill="#ff0000" stroke="#000000" animation_id="0"/>
  <path d="M20 20 L80 20 L80 80 Z" fill="#00ff00" stroke="#000000" animation_id="1"/>
  <circle cx="50" cy="50" r="20" fill="#0000ff" stroke="#000000" animation_id="2"/>
</svg>'''


@pytest.fixture
def simple_svg_file(simple_svg_content, tmp_path):
    """Write a simple SVG to a temp file and return path."""
    svg_path = tmp_path / "test_logo.svg"
    svg_path.write_text(simple_svg_content)
    return str(svg_path)


@pytest.fixture
def svg_no_viewbox():
    """SVG without viewBox attribute."""
    return '''<?xml version="1.0" encoding="utf-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="150">
  <path d="M10 10 L190 10 L190 140 Z" fill="#ff0000" animation_id="0"/>
</svg>'''


@pytest.fixture
def svg_no_viewbox_file(svg_no_viewbox, tmp_path):
    svg_path = tmp_path / "no_viewbox.svg"
    svg_path.write_text(svg_no_viewbox)
    return str(svg_path)


@pytest.fixture
def svg_with_style():
    """SVG with inline style attributes."""
    return '''<?xml version="1.0" encoding="utf-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100">
  <path d="M10 10 L90 10 L90 90 Z" style="fill:#ff0000;stroke:#000000;opacity:0.8" animation_id="0"/>
  <path d="M20 20 L80 20 L80 80 Z" style="fill:#00ff00;stroke:#333333" animation_id="1"/>
</svg>'''


@pytest.fixture
def svg_with_style_file(svg_with_style, tmp_path):
    svg_path = tmp_path / "styled_logo.svg"
    svg_path.write_text(svg_with_style)
    return str(svg_path)


@pytest.fixture
def svg_px_units():
    """SVG with px units on width/height."""
    return '''<?xml version="1.0" encoding="utf-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="100px" height="100px" viewBox="0 0 100 100">
  <path d="M10 10 L90 10 L90 90 Z" fill="#ff0000" animation_id="0"/>
</svg>'''


@pytest.fixture
def svg_px_units_file(svg_px_units, tmp_path):
    svg_path = tmp_path / "px_units.svg"
    svg_path.write_text(svg_px_units)
    return str(svg_path)
