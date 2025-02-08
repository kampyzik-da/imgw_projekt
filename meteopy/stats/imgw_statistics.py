from __future__ import annotations

from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import pearsonr

from meteopy.consts.dirs import DATA_DIR
from meteopy.eda.imgw_eda_visualizer import MAX_STATIONS
from meteopy.preprocessing.imgw_handler import SEPARATED_DIR
from meteopy.utils.log_utils import get_logger

logger = get_logger(__name__)

STATS_DIR = DATA_DIR / "statistics"
STATS_DIR.mkdir(parents=True, exist_ok=True)

YEAR_THRESHOLD = 2001
TWELVE = 12
ONE = 1
ID_LEN = 9


class IMGWStatistics:
    def __init__(self) -> None:
        self.categories = ["temperatura", "opady"]

    def stats(self) -> None:
        category = self._chose_category()
        station_ids = self._get_station_ids()
        start_time = self._get_start_time(category)
        end_time = self._get_end_time(category)

        self.calculate_stats(category, station_ids, start_time, end_time)

    def _chose_category(self) -> str:
        while True:
            choice = (
                input("Wybierz kategorię (temperatura/opady) dla której będą obliczane statystyki: ").strip().lower()
            )
            if choice in self.categories:
                return choice
            logger.warning("Niepoprawna kategoria. Wybierz spośród: temperatura, opady")

    @classmethod
    def _get_start_time(cls, category: str) -> datetime:
        valid_range = (1951, 2024) if category == "temperatura" else (1950, 2024)

        while True:
            try:
                start_time = input(
                    f"Podaj datę początkową z zakresu {valid_range[0]} - {valid_range[1]} w formacie YYYY.MM.DD: "
                ).strip()
                start_date = datetime.strptime(start_time, "%Y.%m.%d")
                if valid_range[0] <= start_date.year <= valid_range[1]:
                    return start_date
                logger.warning("Nieprawidłowy rok. Spróbuj ponownie.")
            except ValueError:
                logger.warning("Nieprawidłowy format date. Spróbuj ponownie.")

    @classmethod
    def _get_end_time(cls, category: str) -> str:
        valid_range = (1951, 2024) if category == "temperatura" else (1950, 2024)

        while True:
            try:
                end_time = input(
                    f"Podaj datę końcową z zakresu {valid_range[0]} - {valid_range[1]} w formacie YYYY.MM.DD: "
                ).strip()
                end_date = datetime.strptime(end_time, "%Y.%m.%d")
                if valid_range[0] <= end_date.year <= valid_range[1]:
                    return end_date
                logger.warning("Nieprawidłowy rok. Spróbuj ponownie.")
            except ValueError:
                logger.warning("Nieprawidłowy format daty. Spróbuj ponownie.")

    @staticmethod
    def _get_station_ids() -> list:
        while True:
            station_ids_input = input(
                "Podaj maksymalnie 10 numerów ID stacji (każdy po 9 cyfr, oddzielone spacją lub przecinkiem): "
            ).strip()

            # Podział po przecinku lub spacji
            station_ids = [stat_id.strip() for stat_id in station_ids_input.replace(",", " ").split()]

            if len(station_ids) > MAX_STATIONS:
                logger.warning("Zbyt wiele stacji. Ogranicz do %s.", MAX_STATIONS)
                continue

            # Sprawdzenie poprawności ID stacji (9 cyfr)
            if all(len(stat_id) == ID_LEN and stat_id.isdigit() for stat_id in station_ids):
                return station_ids
            logger.warning("Nieprawidłowy ID stacji. Każde ID musi mieć dokładnie 9 cyfr. Spróbuj ponownie.")

    def calculate_stats(self, category: str, station_ids: list, start_time: str, end_time: str) -> None:
        if not station_ids:
            logger.warning("Nie podano żadnych stacji.")
            station_ids = self._get_all_station_ids()

        if len(station_ids) > MAX_STATIONS:
            logger.warning("Zbyt wiele stacji. Ograniczam do %s.", {MAX_STATIONS})
            station_ids = station_ids[:MAX_STATIONS]

        data = self._load_data(station_ids, category, start_time, end_time)
        if data.empty:
            logger.warning("Brak danych do obliczeń.")
            return
        self.calculate_basic_stats(data, category, start_time, end_time)
        self.calculate_correlation(data, category, start_time, end_time)

    @staticmethod
    def _load_data(station_ids: list, category: str, start_time: str, end_time: str) -> pd.DataFrame:
        all_data = []

        for station_id in station_ids:
            file_patterns = IMGWStatistics._get_file_patterns(station_id, category, start_time, end_time)
            station_data = []

            logger.info("File patterns for station %s: %s", station_id, file_patterns)  # Debugging statement

            for file_pattern in file_patterns:
                file_path = SEPARATED_DIR / file_pattern
                logger.info("Checking file: %s", file_path)
                if file_path.exists():
                    if category == "temperatura":
                        df1 = pd.read_csv(
                            file_path,
                            usecols=[1, 2, 3, 8, 12],
                            names=["Rok", "Miesiąc", "Dzień", "Temperatura", "Opady"],
                            dtype=str,
                        )

                        # Sprawdzamy, czy są puste wartości w kolumnach date
                        df1 = df1.dropna(subset=["Rok", "Miesiąc", "Dzień"])

                        # Łączenie kolumn i konwersja na datetime
                        try:
                            df1["Data"] = pd.to_datetime(
                                df1[["Rok", "Miesiąc", "Dzień"]].astype(str).agg("-".join, axis=1),
                                errors="coerce",
                            )
                        except (ValueError, TypeError) as e:
                            logger.warning("Problem z konwersją daty w stacji %s: %s", station_id, e)

                        df1["Stacja"] = station_id
                        df1["Temperatura"] = pd.to_numeric(df1["Temperatura"], errors="coerce")
                        station_data.append(df1)

                    if category == "opady":
                        df1 = pd.read_csv(
                            file_path,
                            usecols=[1, 2, 3, 4, 7],
                            names=[
                                "Rok",
                                "Miesiąc",
                                "Dzień",
                                "Opady",
                                "Pokrywa śnieżna",
                            ],
                            dtype=str,
                        )

                        # Sprawdzamy, czy są puste wartości w kolumnach date
                        df1 = df1.dropna(subset=["Rok", "Miesiąc", "Dzień"])

                        # Łączenie kolumn i konwersja na datetime
                        try:
                            df1["Data"] = pd.to_datetime(
                                df1[["Rok", "Miesiąc", "Dzień"]].astype(str).agg("-".join, axis=1),
                                errors="coerce",
                            )
                        except ValueError as e:
                            logger.warning("Problem z konwersją date w stacji: %s", e)
                        except TypeError as e:
                            logger.warning("Błąd typu przy konwersji daty w stacji: %s", e)

                        df1["Stacja"] = station_id
                        df1["Opady"] = pd.to_numeric(df1["Opady"], errors="coerce")
                        station_data.append(df1)

                    if station_data:
                        station_df1 = pd.concat(station_data)
                        # Ensure the start_time and end_time are in datetime format for comparison
                        station_df1 = station_df1[
                            (station_df1["Data"] >= start_time) & (station_df1["Data"] <= end_time)
                        ]
                        all_data.append(station_df1)

        return pd.concat(all_data) if all_data else pd.DataFrame()

    @staticmethod
    def _get_file_patterns(station_id: str, category: str, start_time: str, end_time: str) -> list[str]:
        """Generates file names based on the range of years and station ID."""
        start_year = start_time.year
        end_year = end_time.year
        start_month = start_time.month
        end_month = end_time.month

        if start_year == end_year and start_month == end_month:
            return IMGWStatistics._generate_single_month_file_patterns(station_id, category, start_year, start_month)

        return IMGWStatistics._generate_multi_year_file_patterns(
            station_id, category, start_year, end_year, start_month, end_month
        )

    @staticmethod
    def _generate_single_month_file_patterns(station_id: str, category: str, year: int, month: int) -> list[str]:
        """Generates file patterns for a single month."""
        file_patterns = []
        if category == "temperatura":
            file_patterns.append(f"{station_id}_k_d_{month}_{year}.csv")
        elif category == "opady":
            file_patterns.append(f"{station_id}_o_d_{month}_{year}.csv")
        return file_patterns

    @staticmethod
    def _generate_multi_year_file_patterns(
        station_id: str, category: str, start_year: int, end_year: int, start_month: int, end_month: int
    ) -> list[str]:
        """Generates file patterns for multiple years and months."""
        file_patterns = []

        for year in range(start_year, end_year + 1):
            if category == "temperatura":
                file_patterns.extend(
                    IMGWStatistics._generate_temperature_file_patterns(station_id, year, start_month, end_month)
                )
            elif category == "opady":
                file_patterns.extend(
                    IMGWStatistics._generate_precipitation_file_patterns(station_id, year, start_month, end_month)
                )

        return file_patterns

    @staticmethod
    def _generate_temperature_file_patterns(station_id: str, year: int, start_month: int, end_month: int) -> list[str]:
        """Generates temperature file patterns for a given year and month range."""
        file_patterns = []
        if year < YEAR_THRESHOLD:
            file_patterns.append(f"{station_id}_k_d_{year}.csv")
        else:
            if start_month <= TWELVE:
                file_patterns.extend([f"{station_id}_k_d_{month}_{year}.csv" for month in range(start_month, 13)])
            if end_month >= ONE:
                file_patterns.extend([f"{station_id}_k_d_{month}_{year}.csv" for month in range(1, end_month + 1)])
        return file_patterns

    @staticmethod
    def _generate_precipitation_file_patterns(
        station_id: str, year: int, start_month: int, end_month: int
    ) -> list[str]:
        """Generates precipitation file patterns for a given year and month range."""
        file_patterns = []
        if year < YEAR_THRESHOLD:
            file_patterns.append(f"{station_id}_o_d_{year}.csv")
        else:
            if start_month <= TWELVE:
                file_patterns.extend([f"{station_id}_o_d_{month}_{year}.csv" for month in range(start_month, 13)])
            if end_month >= ONE:
                file_patterns.extend([f"{station_id}_o_d_{month}_{year}.csv" for month in range(1, end_month + 1)])
        return file_patterns

    @classmethod
    def calculate_basic_stats(cls, data: pd.DataFrame, category: str, start_time: str, end_time: str) -> None:
        if category == "temperatura":
            aggregated_data = (
                data.groupby("Stacja")
                .agg(
                    Mean=("Temperatura", "mean"),
                    Median=("Temperatura", "median"),
                    Std=("Temperatura", "std"),
                    Q1=("Temperatura", lambda x: np.percentile(x, 25)),
                    Q3=("Temperatura", lambda x: np.percentile(x, 75)),
                    Min=("Temperatura", "min"),
                    Max=("Temperatura", "max"),
                )
                .reset_index()
            )
        else:
            aggregated_data = (
                data.groupby("Stacja")
                .agg(
                    Sum=("Opady", "sum"),
                    Mean=("Opady", "mean"),
                    Median=("Opady", "median"),
                    Std=("Opady", "std"),
                    Q1=("Opady", lambda x: np.percentile(x, 25)),
                    Q3=("Opady", lambda x: np.percentile(x, 75)),
                    Min=("Opady", "min"),
                    Max=("Opady", "max"),
                )
                .reset_index()
            )

        output_file = (
            STATS_DIR / f"{category}_stats_{start_time.strftime('%Y-%m-%d')}_{end_time.strftime('%Y-%m-%d')}.csv"
        )
        aggregated_data.to_csv(output_file, index=False)
        logger.info("Zapisano statystyki do pliku: %s", output_file)
        return aggregated_data

    @staticmethod
    def calculate_correlation(data: pd.DataFrame, category: str, start_time: str, end_time: str) -> None:
        if category == "temperatura":
            data["Temperatura"] = pd.to_numeric(data["Temperatura"], errors="coerce")
            data["Opady"] = pd.to_numeric(data["Opady"], errors="coerce")
            correlation_data = data.dropna(subset=["Temperatura", "Opady"])
            if not correlation_data.empty:
                correlation, p_value = pearsonr(correlation_data["Temperatura"], correlation_data["Opady"])
                logger.info("Korelacja między temperaturą a opadami:%.3f (p=%.3f)", correlation, p_value)
            else:
                logger.warning("Brak danych do obliczenia korelacji dla temperatury.")
                correlation, p_value = None, None

        elif category == "opady":
            data["Opady"] = pd.to_numeric(data["Opady"], errors="coerce")
            data["Pokrywa śnieżna"] = pd.to_numeric(data["Pokrywa śnieżna"], errors="coerce") * 10  # Konwersja cm -> mm
            correlation_data = data.dropna(subset=["Opady", "Pokrywa śnieżna"])
            if not correlation_data.empty:
                correlation, p_value = pearsonr(correlation_data["Opady"], correlation_data["Pokrywa śnieżna"])
                logger.info("Korelacja między opadami a pokrywą śnieżną: %.3f (p=%.3f)", correlation, p_value)
            else:
                logger.warning("Brak danych do obliczenia korelacji dla opadów.")
                correlation, p_value = None, None

        # Ścieżka do pliku statystyk
        stats_file = (
            STATS_DIR / f"{category}_stats_{start_time.strftime('%Y-%m-%d')}_{end_time.strftime('%Y-%m-%d')}.csv"
        )

        # Dopisanie wyniku korelacji do pliku statystyk
        with Path(stats_file).open("a", encoding="utf-8") as f:
            f.write("\nKorelacja,P-Wartość\n")
            if correlation is not None:
                f.write(f"{correlation:.3f},{p_value:.3f}\n")
            else:
                f.write("Brak danych,Brak danych\n")

        logger.info("Dopisano wyniki korelacji do pliku: %s", stats_file)

    @staticmethod
    def _get_all_station_ids() -> list[str]:
        return list({f.name.split("_")[0] for f in Path(SEPARATED_DIR).glob("*.csv") if f.name[:9].isdigit()})


if __name__ == "__main__":
    static = IMGWStatistics()
    static.stats()
