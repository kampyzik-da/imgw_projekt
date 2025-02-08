from __future__ import annotations

from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from meteopy.consts.dirs import DATA_DIR
from meteopy.preprocessing.imgw_handler import SEPARATED_DIR
from meteopy.utils.log_utils import get_logger

logger = get_logger(__name__)

# Stała określająca maksymalną liczbę stacji na raz
MAX_STATIONS = 10

# Katalog do zapisu wykresów
PLOT_DIR = DATA_DIR / "plots"
PLOT_DIR.mkdir(parents=True, exist_ok=True)


class IMGWDataVisualizer:
    def __init__(self) -> None:
        self.categories = ["temperatura", "opady"]

    def visualize(self) -> None:
        category = self._chose_category()
        station_ids = self._get_station_ids()
        start_time = self._get_start_time(category)
        end_time = self._get_end_time(category)

        self.plot_time_series(station_ids, category, start_time, end_time)

    def _chose_category(self) -> str:
        while True:
            choice = (
                input("Wybierz kategorię dla której ma zostać stworzony wykres (temperatura, opady): ").strip().lower()
            )
            if choice in self.categories:
                return choice
            logger.warning("Nieprawidłowy wybór. Spróbuj ponownie.")

    def _get_start_time(self, category: str) -> str:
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
                logger.warning("Nieprawidłowy format daty. Spróbuj ponownie.")

    def _get_end_time(self, category: str) -> str:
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

    def _get_station_ids(self) -> list:
        while True:
            station_ids_input = input(
                "Podaj maksymalnie 10 numerów ID stacji (każdy po 9 cyfr, oddzielone spacją lub przecinkiem): "
            ).strip()

            # Podział po przecinku lub spacji
            station_ids = [stat_id.strip() for stat_id in station_ids_input.replace(",", " ").split()]

            if len(station_ids) > MAX_STATIONS:
                logger.warning(f"Zbyt wiele stacji. Ogranicz do {MAX_STATIONS}.")
                continue

            # Sprawdzenie poprawności ID stacji (9 cyfr)
            if all(len(stat_id) == 9 and stat_id.isdigit() for stat_id in station_ids):
                return station_ids
            logger.warning("Nieprawidłowy ID stacji. Każde ID musi mieć dokładnie 9 cyfr. Spróbuj ponownie.")

    def plot_time_series(self, station_ids: list, category: str, start_time: str, end_time: str) -> None:
        """Tworzy wykres szeregu czasowego dla podanego parametru meteorologicznego w wybranym zakresie czasowym dla
        określonych stacji.
        """
        if not station_ids:
            logger.info("Nie podano ID stacji. Wybieram wszystkie dostępne.")
            station_ids = self._get_all_station_ids()

        if len(station_ids) > MAX_STATIONS:
            logger.info("Wybrano zbyt wiele stacji. Ograniczam do %s.", MAX_STATIONS)
            station_ids = station_ids[:MAX_STATIONS]

        data = self._load_data(station_ids, category, start_time, end_time)
        if data.empty:
            logger.warning("Brak danych do wizualizacji.")
            return

        self._create_plot(data, category, start_time, end_time)

    def _load_data(self, station_ids: list, category: str, start_time: str, end_time: str):
        all_data = []

        for station_id in station_ids:
            file_patterns = self._get_file_patterns(station_id, category, start_time, end_time)
            station_data = []

            logger.info("File patterns for station %s: %s", station_id, file_patterns)  # Debugging statement

            for file_pattern in file_patterns:
                file_path = SEPARATED_DIR / file_pattern
                logger.info("Checking file: %s", file_path)  # Debugging statement
                if file_path.exists():
                    if category == "temperatura":
                        df1 = pd.read_csv(
                            file_path,
                            usecols=[1, 2, 3, 8],
                            names=["Rok", "Miesiąc", "Dzień", "Temperatura"],
                            dtype=str,
                        )

                        # Sprawdzamy, czy są puste wartości w kolumnach daty
                        df1 = df1.dropna(subset=["Rok", "Miesiąc", "Dzień"])

                        # Łączenie kolumn i konwersja na datetime
                        try:
                            df1["Data"] = pd.to_datetime(
                                df1[["Rok", "Miesiąc", "Dzień"]].astype(str).agg("-".join, axis=1),
                                errors="coerce",
                            )
                        except Exception as e:
                            logger.warning("Problem z konwersją daty w stacji %s: %s", station_id, e)

                        df1["Stacja"] = station_id
                        df1["Temperatura"] = pd.to_numeric(df1["Temperatura"], errors="coerce")
                        station_data.append(df1)

                    if category == "opady":
                        df1 = pd.read_csv(
                            file_path,
                            usecols=[1, 2, 3, 4],
                            names=["Rok", "Miesiąc", "Dzień", "Opady"],
                            dtype=str,
                        )

                        # Sprawdzamy, czy są puste wartości w kolumnach daty
                        df1 = df1.dropna(subset=["Rok", "Miesiąc", "Dzień"])

                        # Łączenie kolumn i konwersja na datetime
                        try:
                            df1["Data"] = pd.to_datetime(
                                df1[["Rok", "Miesiąc", "Dzień"]].astype(str).agg("-".join, axis=1),
                                errors="coerce",
                            )
                        except Exception as e:
                            logger.warning(f"Problem z konwersją daty w stacji {station_id}: {e}")

                        df1["Stacja"] = station_id
                        df1["Opady"] = pd.to_numeric(df1["Opady"], errors="coerce")
                        station_data.append(df1)

            if station_data:
                station_df1 = pd.concat(station_data)
                # Ensure the start_time and end_time are in datetime format for comparison
                station_df1 = station_df1[(station_df1["Data"] >= start_time) & (station_df1["Data"] <= end_time)]
                all_data.append(station_df1)

        return pd.concat(all_data) if all_data else pd.DataFrame()

    def _get_file_patterns(self, station_id, category, start_time, end_time):
        """Generuje nazwy plików na podstawie zakresu lat i numeru ID stacji."""
        start_year = start_time.year
        end_year = end_time.year
        start_month = start_time.month
        end_month = end_time.month
        file_patterns = []

        # Jeśli data początkowa i końcowa są w tym samym miesiącu
        if start_year == end_year and start_month == end_month:
            # Dla lat powyżej 2000, używamy tylko jednego pliku
            if category == "temperatura":
                file_patterns.append(f"{station_id}_k_d_{start_month}_{start_year}.csv")
            elif category == "opady":
                file_patterns.append(f"{station_id}_o_d_{start_month}_{start_year}.csv")
        else:
            for year in range(start_year, end_year + 1):
                if category == "temperatura":
                    if year < 2001:
                        file_patterns.append(f"{station_id}_k_d_{year}.csv")
                    elif year == start_year:
                        for month in range(start_month, 13):
                            file_patterns.append(f"{station_id}_k_d_{month}_{year}.csv")
                    elif year == end_year:
                        for month in range(1, end_month + 1):
                            file_patterns.append(f"{station_id}_k_d_{month}_{year}.csv")
                    else:
                        for month in range(1, 13):
                            file_patterns.append(f"{station_id}_k_d_{month}_{year}.csv")
                elif category == "opady":
                    if year < 2001:
                        file_patterns.append(f"{station_id}_o_d_{year}.csv")
                    elif year == start_year:
                        for month in range(start_month, 13):
                            file_patterns.append(f"{station_id}_o_d_{month}_{year}.csv")
                    elif year == end_year:
                        for month in range(1, end_month + 1):
                            file_patterns.append(f"{station_id}_o_d_{month}_{year}.csv")
                    else:
                        for month in range(1, 13):
                            file_patterns.append(f"{station_id}_o_d_{month}_{year}.csv")

        return file_patterns

    def _create_plot(self, data, category, start_time, end_time):
        """Tworzy i zapisuje wykres szeregu czasowego."""
        plt.figure(figsize=(12, 6))
        if category == "temperatura":
            sns.lineplot(data=data, x="Data", y="Temperatura", hue="Stacja", marker="o")
        elif category == "opady":
            sns.lineplot(data=data, x="Data", y="Opady", hue="Stacja", marker="o")

        plt.title(
            f"{category.capitalize()} w okresie {start_time.strftime('%Y-%m-%d')} - {end_time.strftime('%Y-%m-%d')}"
        )
        plt.xlabel("Data")
        plt.ylabel("Wartość")
        plt.xticks(rotation=45)
        plt.legend(title="ID Stacji", bbox_to_anchor=(1.05, 1), loc="upper left")

        filename = PLOT_DIR / f"{category}_{start_time.strftime('%Y-%m-%d')}_{end_time.strftime('%Y-%m-%d')}.png"
        plt.savefig(filename, bbox_inches="tight")
        plt.show()
        print(f"Wykres zapisano jako {filename}")

    def _get_all_station_ids(self):
        """Pobiera wszystkie dostępne ID stacji z plików w katalogu SEPARATED_DIR."""
        return list({f.name.split("_")[0] for f in Path(SEPARATED_DIR).glob("*.csv") if f.name[:9].isdigit()})


if __name__ == "__main__":
    visual = IMGWDataVisualizer()
    visual.visualize()
