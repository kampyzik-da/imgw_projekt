from __future__ import annotations

import unittest
from pathlib import Path

from meteopy.data_fetchers.imgw_fetcher import IMGWDataFetcher


class TestIMGWDataFetcher(unittest.TestCase):
    """Klasa."""

    def setUp(self) -> None:
        self.fetcher = IMGWDataFetcher()
        self.test_dir = Path("test_downloads")  # Define a separate test directory
        self.test_dir.mkdir(parents=True, exist_ok=True)
        self.test_file = self.test_dir / "test_file.txt"
        self.test_file.write_text("Test content")

    def tearDown(self) -> None:
        if self.test_file.exists():
            self.test_file.unlink()
        self.test_dir.rmdir()  # Remove directory after the test

    def test_fetch(self) -> None:
        result = self.fetcher.fetch()
        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()
