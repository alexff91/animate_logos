"""Tests for the Flask web application."""
import os
import pytest
from unittest.mock import patch, MagicMock

from flask_app import app, allowed_file, UPLOAD_FOLDER, ALLOWED_EXTENSIONS, MAX_CONTENT_LENGTH


class TestAllowedFile:
    """Tests for the allowed_file function."""

    def test_svg_file_is_allowed(self):
        assert allowed_file("logo.svg") is True

    def test_uppercase_svg_is_allowed(self):
        assert allowed_file("logo.SVG") is True

    def test_mixed_case_svg_is_allowed(self):
        assert allowed_file("logo.SvG") is True

    def test_png_file_is_not_allowed(self):
        assert allowed_file("image.png") is False

    def test_jpg_file_is_not_allowed(self):
        assert allowed_file("photo.jpg") is False

    def test_no_extension_is_not_allowed(self):
        assert allowed_file("noextension") is False

    def test_empty_string_is_not_allowed(self):
        assert allowed_file("") is False

    def test_dot_svg_is_allowed(self):
        assert allowed_file(".svg") is True

    def test_double_extension(self):
        assert allowed_file("file.png.svg") is True

    def test_svg_prefix_not_allowed(self):
        assert allowed_file("svg.png") is False


class TestAppConfig:
    """Tests for Flask app configuration."""

    def test_upload_folder_configured(self):
        assert app.config['UPLOAD_FOLDER'] == UPLOAD_FOLDER

    def test_max_content_length_configured(self):
        assert app.config['MAX_CONTENT_LENGTH'] == MAX_CONTENT_LENGTH

    def test_max_content_length_is_5mb(self):
        assert MAX_CONTENT_LENGTH == 5 * 1024 * 1024

    def test_allowed_extensions_only_svg(self):
        assert ALLOWED_EXTENSIONS == {'svg'}

    def test_secret_key_is_set(self):
        assert app.secret_key is not None


class TestFlaskRoutes:
    """Tests for Flask route responses."""

    @pytest.fixture(autouse=True)
    def setup(self):
        app.config['TESTING'] = True
        self.client = app.test_client()

    def test_index_get(self):
        response = self.client.get('/')
        assert response.status_code == 200

    def test_index_post_no_file(self):
        response = self.client.post('/', data={}, follow_redirects=True)
        assert response.status_code == 200

    def test_index_post_empty_filename(self):
        from io import BytesIO
        data = {'file': (BytesIO(b''), '')}
        response = self.client.post('/', data=data, content_type='multipart/form-data',
                                    follow_redirects=True)
        assert response.status_code == 200

    def test_index_post_non_svg_file(self):
        from io import BytesIO
        data = {'file': (BytesIO(b'not an svg'), 'test.png')}
        response = self.client.post('/', data=data, content_type='multipart/form-data',
                                    follow_redirects=True)
        assert response.status_code == 200

    @patch('flask_app.Logo')
    def test_index_post_svg_file_processing_error(self, mock_logo_class):
        from io import BytesIO
        mock_logo_class.side_effect = Exception("Test error")

        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        svg_content = b'<svg xmlns="http://www.w3.org/2000/svg"></svg>'
        data = {'file': (BytesIO(svg_content), 'test.svg')}
        response = self.client.post('/', data=data, content_type='multipart/form-data',
                                    follow_redirects=True)
        assert response.status_code == 200

    def test_redirect_button(self):
        response = self.client.get('/redirect_button')
        assert response.status_code == 302

    def test_uploaded_file_not_found(self):
        response = self.client.get('/data/uploads/nonexistent.svg')
        assert response.status_code == 404
