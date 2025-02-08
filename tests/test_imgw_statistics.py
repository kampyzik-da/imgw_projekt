import unittest
from datetime import datetime
from unittest.mock import patch
import pandas as pd
from meteopy.stats.imgw_statistics import IMGWStatistics

class TestIMGWStatistics(unittest.TestCase):
    # Test if category is selected properly
    @patch('builtins.input', return_value='temperatura')
    def test_chose_category(self, mock_input):
        static = IMGWStatistics()
        selected_category = static._chose_category()
        self.assertEqual(selected_category, 'temperatura')

    # Test if start time is parsed correctly
    @patch('builtins.input', return_value='2001.01.01')
    def test_get_start_time(self, mock_input):
        start_time = IMGWStatistics._get_start_time('temperatura')
        self.assertEqual(start_time, datetime(2001, 1, 1))

    # Test if end time is parsed correctly
    @patch('builtins.input', return_value='2020.12.31')
    def test_get_end_time(self, mock_input):
        end_time = IMGWStatistics._get_end_time('opady')
        self.assertEqual(end_time, datetime(2020, 12, 31))

    # Test if file pattern generation works as expected
    def test_generate_file_patterns_single_month(self):
        patterns = IMGWStatistics._generate_single_month_file_patterns('123456789', 'temperatura', 2022, 6)
        self.assertIn('123456789_k_d_6_2022.csv', patterns)

    def test_generate_file_patterns_multi_year(self):
        patterns = IMGWStatistics._generate_multi_year_file_patterns('123456789', 'temperatura', 2022, 2023, 5, 8)
        self.assertTrue(any('123456789_k_d_5_2022.csv' in pattern for pattern in patterns))
        self.assertTrue(any('123456789_k_d_8_2023.csv' in pattern for pattern in patterns))

    # Test data loading function (mocking file loading)
    @patch('pandas.read_csv', return_value=pd.DataFrame({
        'Rok': [2001, 2001],
        'Miesiąc': [1, 2],
        'Dzień': [1, 2],
        'Temperatura': [5, 6],
        'Opady': [10, 15],
    }))
    def test_load_data(self, mock_read_csv):
        data = IMGWStatistics._load_data(['123456789'], 'temperatura', datetime(2001, 1, 1), datetime(2001, 12, 31))
        self.assertEqual(len(data), 2)
        self.assertIn('Temperatura', data.columns)

    # Test basic statistical calculations (mocking data)
    @patch('pandas.DataFrame.groupby', return_value=pd.DataFrame({
        'Stacja': ['123456789'],
        'Mean': [5.5],
        'Median': [5.5],
        'Std': [0.5],
        'Q1': [5.0],
        'Q3': [6.0],
        'Min': [5],
        'Max': [6],
    }))
    def test_calculate_basic_stats(self, mock_groupby):
        data = pd.DataFrame({'Stacja': ['123456789'], 'Temperatura': [5, 6]})
        stats = IMGWStatistics.calculate_basic_stats(data, 'temperatura', datetime(2001, 1, 1), datetime(2001, 12, 31))
        self.assertEqual(stats['Mean'][0], 5.5)
        self.assertEqual(stats['Median'][0], 5.5)

if __name__ == '__main__':
    unittest.main()
