"""Moduł odpowiedzialny za pobieranie danych meteorologicznych z serwisu IMGW.

Zawiera klasę `IMGWDataFetcher`, która umożliwia pobieranie danych z serwisów
IMGW (Instytut Meteorologii i Gospodarki Wodnej) dotyczących różnych kategorii,
takich jak klimat, opady i dane SYNOP. Użytkownik może wybrać kategorię danych
oraz rok, a następnie plik jest pobierany i zapisywany lokalnie.

Moduł obsługuje również rozpakowywanie plików ZIP po pobraniu.

Główne funkcje:
- `fetch()`: Główna funkcja pobierająca dane.
- `download_file()`: Pobiera plik i zapisuje go na dysku.
- `_choose_category()`: Umożliwia użytkownikowi wybór kategorii danych.
- `_get_year()`: Pobiera rok w zależności od kategorii danych.
- `_construct_url()`: Buduje pełny URL do pobrania pliku.
- `_choose_synop_station()`: Umożliwia wybór numeru stacji SYNOP.

"""

from __future__ import annotations

import os
import zipfile
from pathlib import Path

import requests

from meteopy.consts.dirs import KLIMAT_DIR, OPAD_DIR, SYNOP_DIR
from meteopy.utils.log_utils import get_logger

logger = get_logger(__name__)

BASE_URL = "https://danepubliczne.imgw.pl/data/dane_pomiarowo_obserwacyjne/dane_meteorologiczne/dobowe"

HTTP_OK = 200
START_YEAR = 1960
END_YEAR = 1965
START_YEAR_O = 1950
END_YEAR_O = 1955
ROK = 2001


class IMGWDataFetcher:
    """Klasa do pobierania danych meteorologicznych z serwisu IMGW."""

    def __init__(self) -> None:
        self.categories: dict[str, Path] = {
            "klimat": KLIMAT_DIR,
            "opad": OPAD_DIR,
            "synop": SYNOP_DIR,
        }

    def fetch(self) -> None:
        """Główna funkcja pobierająca dane."""
        category = self._choose_category()
        year = self._get_year(category)
        file_url, save_path = self._construct_url(category, year)

        self.download_file(file_url, save_path, unzip=True)

    def download_file(self, url: str, save_path: Path, unzip: bool = True) -> None:
        """Pobiera plik z internetu i zapisuje go lokalnie.

        Opcjonalnie rozpakowuje plik ZIP.

        """
        # Sprawdź, czy katalog istnieje, jeśli nie, stwórz go
        if not save_path.parent.exists():
            save_path.parent.mkdir(parents=True, exist_ok=True)

        if save_path.exists():
            logger.info("Plik %s już istnieje, pomijam pobieranie.", save_path.name)
            return

        logger.info("Pobieranie pliku: %s", url)
        response = requests.get(url, stream=True, timeout=10)

        if response.status_code == HTTP_OK:
            with save_path.open("wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            logger.info("Pobrano plik: %s", save_path)

            if unzip and save_path.suffix == ".zip":
                self._unzip_file(save_path)
        else:
            logger.error("Błąd pobierania pliku: %s (Status: %s)", url, response.status_code)

    def _unzip_file(self, zip_path: Path) -> None:
        """Wypakowuje plik ZIP do tego samego katalogu."""
        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            zip_ref.extractall(zip_path.parent)
        logger.info("Wypakowano: %s", zip_path)
        os.remove(zip_path)  # Usuwamy ZIP po rozpakowaniu

    def _choose_category(self) -> str:
        """Pozwala użytkownikowi wybrać kategorię danych."""
        while True:
            choice = input("Wybierz kategorię danych (klimat, opad, synop): ").strip().lower()
            if choice in self.categories:
                return choice
            logger.warning("Nieprawidłowy wybór. Spróbuj ponownie.")

    def _get_year(self, category: str) -> int:
        """Pobiera od użytkownika poprawny rok w zależności od kategorii."""
        if category == "klimat":
            valid_range = (1951, 2024)
        elif category == "opad":
            valid_range = (1950, 2024)
        else:  # synop
            valid_range = (1960, 2024)

        while True:
            try:
                year = int(input(f"Podaj rok z zakresu {valid_range[0]} - {valid_range[1]}: "))
                if valid_range[0] <= year <= valid_range[1]:
                    return year
            except ValueError:
                pass
            logger.warning("Nieprawidłowy rok. Spróbuj ponownie.")

    def _get_klimat_url(self, year: int) -> str:
        """Zwraca URL dla kategorii 'klimat' w zależności od roku."""
        base_path = f"{BASE_URL}/klimat"

        if year >= ROK:
            month = input("Podaj number miesiąca (1-12): ").zfill(2)
            filename = f"{year}_{month}_k.zip"
            return f"{base_path}/{year}/{filename}"

        start_period = year - (year % 5 - 1) if year % 5 != 0 else year - 4
        filename = f"{year}_k.zip"
        return f"{base_path}/{start_period}_{start_period + 4}/{filename}"

    def _get_opad_url(self, year: int) -> str:
        """Zwraca URL dla kategorii 'opad' w zależności od roku."""
        base_path = f"{BASE_URL}/opad"

        if year >= ROK:
            month = input("Podaj number miesiąca (1-12): ").zfill(2)
            filename = f"{year}_{month}_o.zip"
            return f"{base_path}/{year}/{filename}"

        if START_YEAR_O <= year <= END_YEAR_O:
            filename = f"{year}_o.zip"
            return f"{base_path}/1950_1955/{filename}"

        start_period = year - (year % 5 - 1) if year % 5 != 0 else year - 4
        filename = f"{year}_o.zip"
        return f"{base_path}/{start_period}_{start_period + 4}/{filename}"

    def _get_synop_url(self, year: int, station_id: str) -> str:
        """Zwraca URL dla kategorii 'synop' w zależności od roku i stacji."""
        base_path = f"{BASE_URL}/synop"

        if year >= ROK:
            filename = f"{year}_{station_id}_s.zip"
            return f"{base_path}/{year}/{filename}"

        if START_YEAR <= year <= END_YEAR:
            start_period = START_YEAR
            filename = f"{start_period}_{start_period + 5}_{station_id}_s.zip"
            return f"{base_path}/1960_1965/{filename}"

        start_period = year - (year % 5 - 1) if year % 5 != 0 else year - 4
        filename = f"{start_period}_{start_period + 4}_{station_id}_s.zip"
        return f"{base_path}/{start_period}_{start_period + 4}/{filename}"

    from pathlib import Path

    def _construct_url(self, category: str, year: int) -> tuple[str, Path]:
        """Tworzy URL do pobrania odpowiedniego pliku."""
        if category == "klimat":
            full_url = self._get_klimat_url(year)
        elif category == "opad":
            full_url = self._get_opad_url(year)
        else:  # synop
            station_id = self._choose_synop_station(year)
            full_url = self._get_synop_url(year, station_id)

        # Konwersja filename na obiekt Path
        filename = full_url.split("/")[-1]
        save_path = self.categories[category] / Path(filename)  # Zmiana tutaj
        return full_url, save_path

    def _choose_synop_station(self, year: int) -> str:
        """Pozwala użytkownikowi wpisać dowolny number stacji."""
        min_station, max_station = 100, 695  # Przedział dostępnych numerów stacji

        while True:
            try:
                station_id = input(f"Podaj number stacji (zakres: {min_station}-{max_station}): ").strip()
                if not station_id.isdigit():
                    raise ValueError("Number stacji musi składać się wyłącznie z cyfr.")

                station_id = int(station_id)
                if not min_station <= station_id <= max_station:
                    raise ValueError(f"Number stacji musi być w przedziale {min_station}-{max_station}.")

                if year >= ROK:
                    test_url = f"{BASE_URL}/synop/{year}/{year}_{station_id}_s.zip"
                elif START_YEAR <= year <= END_YEAR:
                    test_url = f"{BASE_URL}/synop/1960_1965/1960_1965_{station_id}_s.zip"
                else:
                    if year % 5 == 0:
                        start_period = year - 4
                    else:
                        start_period = year - (year % 5 - 1)
                    test_url = (
                        f"{BASE_URL}/synop/{start_period}_{start_period + 4}/"
                        f"{start_period}_{start_period + 4}_{station_id}_s.zip"
                    )

                # Sprawdzamy, czy plik istnieje na serwerze
                response = requests.head(test_url, timeout=10)
                if response.status_code == 200:
                    return str(station_id)
                logger.warning("Podany number stacji nie istnieje lub plik nie jest dostępny. Spróbuj ponownie.")
            except ValueError as e:
                logger.warning(str(e))


if __name__ == "__main__":
    fetcher = IMGWDataFetcher()
    fetcher.fetch()
