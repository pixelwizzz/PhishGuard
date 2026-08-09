"""Unit test verifying module import integrity of Streamlit UI layer."""

from __future__ import annotations

import unittest


class TestStreamlitImports(unittest.TestCase):
    """Test suite ensuring Streamlit UI modules load without import errors."""

    def test_streamlit_modules_importable(self):
        """Verify theme, api_client, and components modules import cleanly."""
        from app.streamlit.api_client import check_api_health
        from app.streamlit.components import render_header
        from app.streamlit.theme import inject_custom_theme

        self.assertTrue(callable(check_api_health))
        self.assertTrue(callable(render_header))
        self.assertTrue(callable(inject_custom_theme))


if __name__ == "__main__":
    unittest.main()
