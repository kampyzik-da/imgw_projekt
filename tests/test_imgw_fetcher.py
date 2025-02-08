import unittest
from unittest.mock import patch, MagicMock
from pathlib import Path
from io import BytesIO
import requests

from meteopy.data_fetchers.imgw_fetcher import IMGWDataFetcher

class TestIMGWDataFetcher(unittest.TestCase):

    def setUp(self):
        """Przygotowanie instancji do testów."""
        self.fetcher = IMGWDataFetcher()

    @patch('requests.get')
    def test_download_file_success(self, mock_get):
        """Testujemy pobieranie pliku przy udanym połączeniu HTTP."""
        url = "https://example.com/file.zip"
        save_path = Path("test.zip")
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.iter_content = MagicMock(return_value=[b"data"])
        mock_get.return_value = mock_response

        self.fetcher.download_file(url, save_path)

        # Sprawdzamy, czy plik został zapisany
        mock_get.assert_called_once_with(url, stream=True, timeout=10)
        self.assertTrue(save_path.exists())
        save_path.unlink()  # Usuwamy plik po teście

    @patch('requests.get')
    def test_download_file_failure(self, mock_get):
        """Testujemy pobieranie pliku przy nieudanym połączeniu HTTP."""
        url = "https://example.com/file.zip"
        save_path = Path("test.zip")
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response

        self.fetcher.download_file(url, save_path)

        # Sprawdzamy, czy plik nie został zapisany
        mock_get.assert_called_once_with(url, stream=True, timeout=10)
        self.assertFalse(save_path.exists())

    @patch('builtins.input', return_value='klimat')
    def test_choose_category(self, mock_input):
        """Testujemy wybór kategorii danych."""
        category = self.fetcher._choose_category()
        self.assertEqual(category, 'klimat')

    @patch('builtins.input', return_value='2020')
    def test_get_year_klimat(self, mock_input):
        """Testujemy poprawność wyboru roku w kategorii 'klimat'."""
        year = self.fetcher._get_year('klimat')
        self.assertEqual(year, 2020)

    @patch('builtins.input', return_value='2020')
    @patch('requests.head')
    def test_choose_synop_station(self, mock_head, mock_input):
        """Testujemy wybór stacji SYNOP."""
        mock_head.return_value.status_code = 200
        station_id = self.fetcher._choose_synop_station(2020)
        self.assertEqual(station_id, '2020')

    @patch('builtins.input', side_effect=['klimat', '2020'])
    @patch('requests.get')
    def test_construct_url(self, mock_get, mock_input):
        """Testujemy konstrukcję URL do pobierania pliku."""
        mock_get.return_value.status_code = 200
        category = 'klimat'
        year = 2020

        url, save_path = self.fetcher._construct_url(category, year)

        self.assertIn("klimat", url)
        self.assertTrue(save_path.suffix == '.zip')

if __name__ == '__main__':
    unittest.main()
