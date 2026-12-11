import json
import unittest
import urllib.error
from unittest.mock import MagicMock, patch

import autoclicker


class FakeResponse:
    def __init__(self, body):
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, exception_type, exception, traceback):
        return False

    def read(self):
        return self.body


class UpdateCheckTests(unittest.TestCase):
    def create_app_stub(self):
        app = autoclicker.AutoClicker.__new__(autoclicker.AutoClicker)
        app.closing = False
        app.update_check_in_progress = True
        app.check_updates_button = MagicMock()
        app.set_status = MagicMock()
        return app

    def test_parse_version_compares_release_tags_numerically(self):
        self.assertEqual(autoclicker.AutoClicker.parse_version("v1.10.0"), (1, 10, 0))
        self.assertGreater(
            autoclicker.AutoClicker.parse_version("v1.10.0"),
            autoclicker.AutoClicker.parse_version("v1.9.9")
        )

    def test_parse_version_rejects_unexpected_tags(self):
        for invalid_version in (
            "v1.2",
            "v1.2.3-beta",
            "v01.2.3",
            "v١.2.3"
        ):
            with self.subTest(version=invalid_version):
                with self.assertRaises(ValueError):
                    autoclicker.AutoClicker.parse_version(invalid_version)

    @patch("autoclicker.urllib.request.urlopen")
    def test_get_latest_release_returns_tag_version_and_page(self, urlopen):
        urlopen.return_value = FakeResponse(
            json.dumps({"tag_name": "v1.2.0"}).encode("utf-8")
        )

        result = autoclicker.AutoClicker.get_latest_release()

        self.assertEqual(result, (
            "v1.2.0",
            (1, 2, 0),
            f"{autoclicker.RELEASES_PAGE_URL}/tag/v1.2.0"
        ))
        self.assertEqual(urlopen.call_args.kwargs["timeout"], 10)

    @patch("autoclicker.urllib.request.urlopen")
    def test_get_latest_release_surfaces_network_errors(self, urlopen):
        urlopen.side_effect = urllib.error.URLError("offline")

        with self.assertRaises(urllib.error.URLError):
            autoclicker.AutoClicker.get_latest_release()

    @patch("autoclicker.urllib.request.urlopen")
    def test_get_latest_release_rejects_missing_tag(self, urlopen):
        urlopen.return_value = FakeResponse(
            json.dumps({"name": "No tag"}).encode("utf-8")
        )

        with self.assertRaisesRegex(ValueError, "no valid version tag"):
            autoclicker.AutoClicker.get_latest_release()

    @patch("autoclicker.webbrowser.open", return_value=True)
    @patch("autoclicker.messagebox.askyesno", return_value=True)
    def test_new_release_offers_to_open_its_page(
        self,
        ask_yes_no,
        open_browser
    ):
        app = self.create_app_stub()
        release_url = f"{autoclicker.RELEASES_PAGE_URL}/tag/v1.2.0"

        app.handle_update_check_result("v1.2.0", (1, 2, 0), release_url)

        ask_yes_no.assert_called_once()
        open_browser.assert_called_once_with(release_url)
        app.set_status.assert_called_with(
            "Opened release page for v1.2.0",
            "status_success"
        )

    @patch("autoclicker.messagebox.showinfo")
    def test_current_release_reports_that_app_is_up_to_date(self, show_info):
        app = self.create_app_stub()

        app.handle_update_check_result(
            "v1.1.0",
            (1, 1, 0),
            f"{autoclicker.RELEASES_PAGE_URL}/tag/v1.1.0"
        )

        show_info.assert_called_once()
        app.set_status.assert_called_with("Up to date (1.1.0)", "status_success")


if __name__ == "__main__":
    unittest.main()
