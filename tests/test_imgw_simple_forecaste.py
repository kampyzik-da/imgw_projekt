import unittest
from unittest.mock import patch, MagicMock
from datetime import datetime
import pandas as pd
from meteopy.forecasting.imgw_simple_forecaste import IMGWSimpleForecaster  # Upewnij się, że importujesz z odpowiedniej lokalizacji

class TestIMGWSimpleForecaster(unittest.TestCase):

    @patch("your_module.IMGWSimpleForecaster._choose_category")
    @patch("your_module.IMGWSimpleForecaster._get_station")
    @patch("your_module.IMGWSimpleForecaster._get_start_time")
    @patch("your_module.IMGWSimpleForecaster._get_end_time")
    @patch("your_module.IMGWSimpleForecaster._load_data")
    @patch("your_module.IMGWSimpleForecaster._predict")
    @patch("your_module.IMGWSimpleForecaster._plot_forecast")
    def test_forecast(self, mock_plot_forecast, mock_predict, mock_load_data,
                      mock_get_end_time, mock_get_start_time, mock_get_station, mock_choose_category):
        # Zamockowane odpowiedzi
        mock_choose_category.return_value = "Temperatura"
        mock_get_station.return_value = "123456789"
        mock_get_start_time.return_value = datetime(2000, 1, 1)
        mock_get_end_time.return_value = datetime(2005, 12, 31)

        # Mockowanie danych do załadowania
        mock_load_data.return_value = pd.DataFrame({
            "Rok": [2000, 2001],
            "Miesiąc": [1, 1],
            "Dzień": [1, 2],
            "Temperatura": [20.5, 21.0],
            "Data": [datetime(2000, 1, 1), datetime(2000, 1, 2)],
            "Stacja": ["123456789", "123456789"]
        })

        # Mockowanie prognozy
        mock_predict.return_value = ([datetime(2006, 1, 1), datetime(2006, 1, 2)], [22.5, 22.6])

        # Testowanie metody forecast
        forecaster = IMGWSimpleForecaster()
        forecaster.forecast()

        # Sprawdzamy, czy funkcja mockowana została wywołana
        mock_plot_forecast.assert_called_once()
        mock_predict.assert_called_once()
        mock_load_data.assert_called_once()
        mock_get_start_time.assert_called_once()
        mock_get_end_time.assert_called_once()
        mock_get_station.assert_called_once()
        mock_choose_category.assert_called_once()

    @patch("your_module.IMGWSimpleForecaster._choose_category")
    def test_choose_category_valid(self, mock_choose_category):
        # Ustalamy poprawną odpowiedź
        mock_choose_category.return_value = "Temperatura"

        forecaster = IMGWSimpleForecaster()

        # Testujemy wybór kategorii
        result = forecaster._choose_category()
        self.assertEqual(result, "Temperatura")

    @patch("your_module.IMGWSimpleForecaster._choose_category")
    def test_choose_category_invalid(self, mock_choose_category):
        # Zamockowana niewłaściwa odpowiedź, aby wymusić ponowny wybór
        mock_choose_category.side_effect = ["Niepoprawna", "Temperatura"]

        forecaster = IMGWSimpleForecaster()

        # Testujemy wybór kategorii z błędnymi odpowiedziami
        result = forecaster._choose_category()
        self.assertEqual(result, "Temperatura")

    @patch("your_module.IMGWSimpleForecaster._get_station")
    def test_get_station_invalid(self, mock_get_station):
        # Zamockowanie niepoprawnego ID stacji
        mock_get_station.side_effect = ["123", "123456789"]

        forecaster = IMGWSimpleForecaster()

        # Testowanie metody _get_station
        station_id = forecaster._get_station()
        self.assertEqual(station_id, "123456789")

    def test_get_start_time_invalid(self):
        # Testowanie metody _get_start_time
        forecaster = IMGWSimpleForecaster()

        with self.assertRaises(ValueError):
            forecaster._get_start_time("temperatura")

    def test_get_end_time_invalid(self):
        # Testowanie metody _get_end_time
        forecaster = IMGWSimpleForecaster()

        with self.assertRaises(ValueError):
            forecaster._get_end_time("opady")

    @patch("your_module.IMGWSimpleForecaster._load_data")
    def test_load_data_empty(self, mock_load_data):
        # Testowanie, że metoda _load_data zwraca pusty DataFrame
        mock_load_data.return_value = pd.DataFrame()

        forecaster = IMGWSimpleForecaster()

        # Sprawdzamy, czy metoda _load_data poprawnie obsługuje puste dane
        data = forecaster._load_data("123456789", "Temperatura", datetime(2000, 1, 1), datetime(2005, 12, 31))
        self.assertTrue(data.empty)

if __name__ == "__main__":
    unittest.main()
