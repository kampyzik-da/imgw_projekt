import unittest
from unittest.mock import patch, MagicMock
from pathlib import Path
import pandas as pd
from meteopy.preprocessing.imgw_handler import IMGWDataHandler, SEPARATED_DIR


class TestIMGWDataHandler(unittest.TestCase):

    @patch("your_module.IMGWDataHandler.process_directory")
    def test_divide_downloaded(self, mock_process_directory):
        """Testuje metodę divide_downloaded."""

        # Tworzymy instancję handlera
        handler = IMGWDataHandler()

        # Uruchamiamy metodę divide_downloaded
        handler.divide_downloaded()

        # Sprawdzamy, czy process_directory została wywołana 3 razy (dla 3 katalogów: KLIMAT, OPAD, SYNOP)
        self.assertEqual(mock_process_directory.call_count, 3)
        mock_process_directory.assert_any_call(Path("KLIMAT_DIR"), "KLIMAT")
        mock_process_directory.assert_any_call(Path("OPAD_DIR"), "OPAD")
        mock_process_directory.assert_any_call(Path("SYNOP_DIR"), "SYNOP")

    @patch("your_module.pd.read_csv")
    @patch("your_module.IMGWDataHandler._save_station_data")
    def test_process_file(self, mock_save_station_data, mock_read_csv):
        """Testuje metodę process_file."""

        handler = IMGWDataHandler()

        # Mockujemy wynik wczytania CSV
        mock_df = MagicMock()
        mock_df.shape = (5, 3)  # 5 wierszy, 3 kolumny
        mock_df.groupby.return_value = {
            "station1": mock_df,
            "station2": mock_df
        }
        mock_read_csv.return_value = mock_df

        # Ścieżka do pliku testowego
        file_path = Path("test.csv")

        # Uruchamiamy metodę process_file
        handler._process_file(file_path)

        # Sprawdzamy, czy _save_station_data została wywołana z odpowiednimi argumentami
        self.assertEqual(mock_save_station_data.call_count, 2)  # Dwa różne stacje
        mock_save_station_data.assert_any_call("station1", mock_df, file_path)
        mock_save_station_data.assert_any_call("station2", mock_df, file_path)

    @patch("your_module.pd.read_csv")
    @patch("your_module.IMGWDataHandler._save_station_data")
    def test_process_file_empty_data(self, mock_save_station_data, mock_read_csv):
        """Testuje metodę process_file, gdy dane są puste."""

        handler = IMGWDataHandler()

        # Mockujemy wynik wczytania CSV z pustymi danymi
        mock_df = MagicMock()
        mock_df.shape = (0, 3)  # Brak danych
        mock_read_csv.return_value = mock_df

        # Ścieżka do pliku testowego
        file_path = Path("test_empty.csv")

        # Uruchamiamy metodę process_file
        handler._process_file(file_path)

        # Sprawdzamy, czy _save_station_data nie została wywołana, ponieważ dane są puste
        mock_save_station_data.assert_not_called()

    @patch("your_module.pd.DataFrame.to_csv")
    @patch("your_module.IMGWDataHandler._process_file")
    def test_save_station_data(self, mock_process_file, mock_to_csv):
        """Testuje metodę _save_station_data."""

        handler = IMGWDataHandler()

        # Przygotowujemy dane mockowane
        mock_station_data = MagicMock()
        mock_station_data.empty = False
        mock_station_data.to_csv.return_value = None

        # Testujemy zapis dla stacji
        handler._save_station_data("station1", mock_station_data, Path("source.csv"))

        # Sprawdzamy, czy to_csv zostało wywołane, by zapisać dane
        mock_to_csv.assert_called_once_with(SEPARATED_DIR / "station1_source.csv", index=False, header=False,
                                            encoding="utf-8")

    @patch("your_module.pd.read_csv")
    def test_process_file_invalid_encoding(self, mock_read_csv):
        """Testuje, jak procesuje plik z niewłaściwym kodowaniem."""

        handler = IMGWDataHandler()

        # Symulujemy problem z kodowaniem
        mock_read_csv.side_effect = UnicodeDecodeError("utf-8", b"", 0, 1, "invalid start byte")

        # Ścieżka do pliku testowego
        file_path = Path("test_invalid_encoding.csv")

        # Uruchamiamy metodę process_file
        handler._process_file(file_path)

        # Sprawdzamy, czy próbowaliśmy wczytać plik z różnymi kodowaniami
        self.assertEqual(mock_read_csv.call_count, 2)


if __name__ == "__main__":
    unittest.main()
