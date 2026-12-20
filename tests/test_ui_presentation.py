"""Focused offline tests for the new glass dashboard's presentation contract."""
import pathlib
import tomllib
import unittest

from streamlit.testing.v1 import AppTest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def html(at):
    return "\n".join(x.value for x in at.get("html"))


class GlassPresentationTests(unittest.TestCase):
    def start(self):
        at = AppTest.from_file(str(ROOT / "main.py"), default_timeout=15).run()
        self.assertFalse(at.exception)
        return at

    def test_native_theme_config(self):
        with (ROOT / ".streamlit/config.toml").open("rb") as file:
            theme = tomllib.load(file)["theme"]
        self.assertEqual(theme["light"]["backgroundColor"], "#F5F7F2")
        self.assertEqual(theme["dark"]["backgroundColor"], "#0B1410")
        self.assertNotEqual(theme["light"]["textColor"], theme["dark"]["textColor"])

    def test_dashboard_preserves_native_widgets(self):
        at = self.start()
        markup = html(at)
        self.assertIn('class="fd-hero"', markup)
        self.assertIn('class="fd-glass"', markup)
        self.assertIn("prefers-reduced-motion", markup)
        self.assertIn("light-dark(", markup)
        self.assertEqual(at.radio(key="fd_language").value, "English")
        self.assertEqual(at.selectbox(key="fd_mode_selector").value, "live")
        self.assertTrue(at.button(key="fd_analyze_button").disabled)
        self.assertEqual(at.radio(key="fd_crop").value, "Wheat")
        self.assertEqual(at.radio(key="fd_location_mode").value, "city")
        self.assertTrue(at.get("file_uploader"))

    def test_demo_result_orders_actionable_information(self):
        at = self.start()
        at.selectbox(key="fd_mode_selector").set_value("tomato_early_blight").run()
        at.button(key="fd_analyze_button").click().run()
        self.assertFalse(at.exception)
        content = html(at)
        self.assertIn('class="fd-card fd-wide fd-diagnosis"', content)
        self.assertIn('class="fd-card fd-compact fd-confidence"', content)
        self.assertIn('class="fd-card fd-weather"', content)
        self.assertIn('class="fd-card fd-actions-card"', content)
        self.assertLess(content.index('class="fd-card fd-weather"'), content.index('class="fd-card fd-actions-card"'))
        self.assertLess(content.index("Recommended next steps"), content.index("Associated symptoms"))
        self.assertIn('role="status" aria-live="polite"', content)
        self.assertIn('role="meter"', content)
        self.assertIn("Rain risk", content)
        self.assertEqual(sum(at.session_state["stats"][k] for k in ("groq_calls", "roboflow_calls", "openrouter_calls")), 0)
        at.radio(key="fd_language").set_value("Roman Urdu").run()
        self.assertFalse(at.exception)
        self.assertIn("Aglay amali qadam", html(at))
        self.assertIn("Tasveer ki jaanch", html(at))


if __name__ == "__main__":
    unittest.main()
