import unittest
from unittest.mock import patch, MagicMock
from datetime import datetime
from pathlib import Path
import pandas as pd

from meteopy.eda.imgw_eda_visualizer import IMGWDataVisualizer
from meteopy.utils.log_utils import get_logger

logger = get_logger(__name__)


class TestIMGWDataVisualizer(unittest.TestCase):

    @patch("builtins.input", side_effect=["temperatura", "1", "2020.01.01", "2021.01.01"])
    def test_chose_category(self, mock_input):
        visual = IMGWDataVisualizer()
        category = visual._chose_category()
        self.assertEqual(category, "temperatura")

    @patch("builtins.input", side_effect=["2020.01.01"])
    def test_get_start_time(self, mock_input):
        visual = IMGWDataVisualizer()
        start_time = visual._get_start_time("temperatura")
        self.assertEqual(start_time, datetime(2020, 1, 1))

    @patch("builtins.input", side_effect=["2021.12.31"])
    def test_get_end_time(self, mock_input):
        visual = IMGWDataVisualizer()
        end_time = visual._get_end_time("temperatura")
        self.assertEqual(end_time, datetime(2021, 12, 31))

    @patch("builtins.input", side_effect=["123456789", "987654321"])
    def test_get_station_ids(self, mock_input):
        visual = IMGWDataVisualizer()
        station_ids = visual._get_station_ids()
        self.assertEqual(station_ids, ["123456789", "987654321"])

    @patch("meteopy.visualization.imgw_visualizer.SEPARATED_DIR.glob", return_value=[Path("123456789_k_d_2020.csv")])
    @patch("pandas.read_csv", return_value=pd.DataFrame({
        "Rok": [2020], "Miesiąc": [1], "Dzień": [1], "Temperatura": [5.5]}))
    def test_load_data(self, mock_read_csv, mock_glob):
        visual = IMGWDataVisualizer()
        data = visual._load_data(["123456789"], "temperatura", datetime(2020, 1, 1), datetime(2020, 12, 31))
        self.assertEqual(len(data), 1)
        self.assertEqual(data["Temperatura"].iloc[0], 5.5)

    @patch("meteopy.visualization.imgw_visualizer.SEPARATED_DIR.glob", return_value=[Path("123456789_k_d_2020.csv")])
    @patch("pandas.read_csv", return_value=pd.DataFrame({
        "Rok": [2020], "Miesiąc": [1], "Dzień": [1], "Temperatura": [5.5]}))
    @patch("matplotlib.pyplot.savefig")  # Zamiast faktycznie zapisywać wykres
    @patch("matplotlib.pyplot.show")  # Zamiast wyświetlać wykres
    def test_create_plot(self, mock_show, mock_savefig, mock_read_csv, mock_glob):
        visual = IMGWDataVisualizer()
        data = pd.DataFrame({
            "Data": [datetime(2020, 1, 1)],
            "Temperatura": [5.5],
            "Stacja": ["123456789"]
        })
        visual._create_plot(data, "temperatura", datetime(2020, 1, 1), datetime(2020, 12, 31))
        mock_savefig.assert_called_once()
        mock_show.assert_called_once()

    @patch("meteopy.visualization.imgw_visualizer.SEPARATED_DIR.glob", return_value=[])
    def test_load_data_empty(self, mock_glob):
        visual = IMGWDataVisualizer()
        data = visual._load_data(["123456789"], "temperatura", datetime(2020, 1, 1), datetime(2020, 12, 31))
        self.assertTrue(data.empty)


if __name__ == "__main__":
    unittest.main()
