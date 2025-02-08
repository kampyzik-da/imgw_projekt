from __future__ import annotations

from datetime import datetime, timedelta

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.linear_model import LinearRegression

from meteopy.consts.dirs import DATA_DIR
from meteopy.preprocessing.imgw_handler import SEPARATED_DIR
from meteopy.utils.log_utils import get_logger

logger = get_logger(__name__)

PREDICTED_DIR = DATA_DIR / "predictions"
PREDICTED_DIR.mkdir(parents=True, exist_ok=True)

NINE = 9


class IMGWSimpleForecaster:
    def __init__(self) -> None:
        self.categories = ["Temperatura", "Opady"]

    def forecast(self) -> None:
        category = self._choose_category()
        station_id = self._get_station()
        start_date = self._get_start_time(category)
        end_date = self._get_end_time(category)

        data = self._load_data(station_id, category, start_date, end_date)
        if data.empty:
            logger.warning("Brak danych do prognozy.")
            return

        forecast_dates, forecast_values = self._predict(data, category)
        self._plot_forecast(
            data,
            forecast_dates,
            forecast_values,
            category,
            station_id,
            start_date,
            end_date,
        )

    def _choose_category(self) -> str:
        while True:
            choice = (
                input("Wybierz kategorię (temperatura/opady) dla której będą obliczane statystyki: ")
                .strip()
                .capitalize()
            )
            if choice in self.categories:
                return choice
            logger.warning("Niepoprawna kategoria. Wybierz spośród: temperatura, opady")

    def _get_start_time(self, category: str) -> datetime:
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

    def _get_end_time(self, category: str) -> datetime:
        valid_range = (1951, 2024) if category == "temperatura" else (1950, 2024)

        while True:
            try:
                start_time = input(
                    f"Podaj datę końcową z zakresu {valid_range[0]} - {valid_range[1]} w formacie YYYY.MM.DD: "
                ).strip()
                start_date = datetime.strptime(start_time, "%Y.%m.%d")
                if valid_range[0] <= start_date.year <= valid_range[1]:
                    return start_date
                logger.warning("Nieprawidłowy rok. Spróbuj ponownie.")
            except ValueError:
                logger.warning("Nieprawidłowy format date. Spróbuj ponownie.")

    def _get_station(self) -> str:
        while True:
            station_id = input("Podaj ID stacji dla której chcesz otrzymać prognozę: ").strip()
            if len(station_id) == NINE and station_id.isdigit():
                return station_id
            logger.warning("Nieprawidłowy format ID stacji. Spróbuj ponownie.")

    def _load_data(self, station_id, category, start_time, end_time):
        all_data = []

        file_patterns = self._get_file_patterns(station_id, category, start_time, end_time)
        station_data = []

        print(f"File patterns for station {station_id}: {file_patterns}")  # Debugging statement

        for file_pattern in file_patterns:
            file_path = SEPARATED_DIR / file_pattern
            print(f"Checking file: {file_path}")  # Debugging statement
            if file_path.exists():
                if category == "Temperatura":
                    df = pd.read_csv(
                        file_path,
                        usecols=[1, 2, 3, 8],
                        names=["Rok", "Miesiąc", "Dzień", "Temperatura"],
                        dtype=str,
                    )

                    # Sprawdzamy, czy są puste wartości w kolumnach date
                    df = df.dropna(subset=["Rok", "Miesiąc", "Dzień"])

                    # Łączenie kolumn i konwersja na datetime
                    try:
                        df["Data"] = pd.to_datetime(
                            df[["Rok", "Miesiąc", "Dzień"]].astype(str).agg("-".join, axis=1),
                            errors="coerce",
                        )
                    except Exception as e:
                        logger.warning(f"Problem z konwersją date w stacji {station_id}: {e}")

                    df["Stacja"] = station_id
                    df["Temperatura"] = pd.to_numeric(df["Temperatura"], errors="coerce")
                    station_data.append(df)

                if category == "Opady":
                    df = pd.read_csv(
                        file_path,
                        usecols=[1, 2, 3, 4],
                        names=["Rok", "Miesiąc", "Dzień", "Opady"],
                        dtype=str,
                    )

                    # Sprawdzamy, czy są puste wartości w kolumnach date
                    df = df.dropna(subset=["Rok", "Miesiąc", "Dzień"])

                    # Łączenie kolumn i konwersja na datetime
                    try:
                        df["Data"] = pd.to_datetime(
                            df[["Rok", "Miesiąc", "Dzień"]].astype(str).agg("-".join, axis=1),
                            errors="coerce",
                        )
                    except Exception as e:
                        logger.warning(f"Problem z konwersją date w stacji {station_id}: {e}")

                    df["Stacja"] = station_id
                    df["Opady"] = pd.to_numeric(df["Opady"], errors="coerce")
                    station_data.append(df)

        if station_data:
            station_df = pd.concat(station_data)
            # Ensure the start_time and end_time are in datetime format for comparison
            station_df = station_df[(station_df["Data"] >= start_time) & (station_df["Data"] <= end_time)]
            all_data.append(station_df)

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
            if category == "Temperatura":
                file_patterns.append(f"{station_id}_k_d_{start_month}_{start_year}.csv")
            elif category == "Opady":
                file_patterns.append(f"{station_id}_o_d_{start_month}_{start_year}.csv")
        else:
            for year in range(start_year, end_year + 1):
                if category == "Temperatura":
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
                elif category == "Opady":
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

    def _predict(self, data: pd.DataFrame, category: str):
        data = data.sort_values("Data")
        data["Dni"] = (data["Data"] - data["Data"].min()).dt.days

        model = LinearRegression()
        model.fit(data[["Dni"]], data[category])

        last_day = data["Dni"].max()
        forecast_days = pd.DataFrame({"Dni": [last_day + i for i in range(1, 31)]})

        forecast_values = model.predict(forecast_days)

        forecast_dates = [data["Data"].max() + timedelta(days=i) for i in range(1, 31)]
        return forecast_dates, forecast_values

    def _plot_forecast(
        self,
        data,
        forecast_dates,
        forecast_values,
        category,
        station_id,
        start_date,
        end_date,
    ):
        plt.figure(figsize=(10, 5))
        plt.scatter(data["Data"], data[category], label="Dane historyczne", marker="o")
        plt.plot(
            forecast_dates,
            forecast_values,
            label="Prognoza (30 dni)",
            linestyle="dashed",
            marker="x",
            color="red",
        )
        plt.xlabel("Data")
        plt.ylabel(category.capitalize())
        plt.title(f"Prognoza {category} dla stacji {station_id} na 30 dni")
        plt.legend()
        plt.xticks(rotation=45)
        plt.grid()
        filename = PREDICTED_DIR / f"{category}_{start_date.strftime('%Y-%m-%d')}_{end_date.strftime('%Y-%m-%d')}.png"
        plt.savefig(filename, bbox_inches="tight")
        plt.show()
        logger.info("Wykres zapisano jako %s", filename)


if __name__ == "__main__":
    forecaster = IMGWSimpleForecaster()
    forecaster.forecast()
