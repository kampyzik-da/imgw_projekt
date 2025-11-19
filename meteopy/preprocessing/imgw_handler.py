"""Moduł obsługujący przetwarzanie danych IMGW.

Ten moduł zawiera klasę `IMGWDataHandler`, która służy do odczytu, przetwarzania
i podziału danych meteorologicznych IMGW na osobne pliki CSV dla każdej stacji.

"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

import pandas as pd

from meteopy.consts.dirs import DATA_DIR, KLIMAT_DIR, OPAD_DIR, SYNOP_DIR
from meteopy.utils.log_utils import get_logger

logger = get_logger(__name__)

TWO = 2

# Ścieżka docelowa dla podzielonych danych
SEPARATED_DIR = DATA_DIR / "separated"
SEPARATED_DIR.mkdir(parents=True, exist_ok=True)


class IMGWDataHandler:
    """Klasa do przetwarzania i podziału danych IMGW."""

    def __init__(self) -> None:
        """Inicjalizuje obiekt klasy IMGWDataHandler."""

    def divide_downloaded(self) -> None:
        """Odczytuje pobrane pliki z KLIMAT_DIR, OPAD_DIR, SYNOP_DIR i dzieli je na osobne pliki dla każdej stacji."""
        self.process_directory(KLIMAT_DIR, "KLIMAT")
        self.process_directory(OPAD_DIR, "OPAD")
        self.process_directory(SYNOP_DIR, "SYNOP")

    def process_directory(self, directory: Path, category: str) -> None:
        """Przetwarza wszystkie pliki CSV w podanym katalogu."""
        logger.info("🔍 Przetwarzanie plików z katalogu %s: %s", category, directory)

        for file_path in directory.glob("*.csv"):  # Przeglądamy wszystkie pliki CSV
            logger.info("📂 Przetwarzanie pliku: %s", file_path)
            self._process_file(file_path)

    def _process_file(self, file_path: Path) -> None:
        """Przetwarza pojedynczy plik CSV - dzieli dane według stacji."""
        encoding_options = [
            "ISO-8859-2",
            "Windows-1250",
        ]  # Obsługa kodowań dla polskich znaków

        df1: pd.DataFrame | None = None
        for encoding in encoding_options:
            try:
                # Wczytujemy plik CSV, próbując różne kodowania
                df1 = pd.read_csv(file_path, header=None, dtype=str, encoding=encoding)
                break  # Jeśli udało się wczytać plik, przerywamy pętlę
            except UnicodeDecodeError:
                logger.warning("⚠️ Problem z kodowaniem %s, próbuję inne...", encoding)

        if df1 is None:
            logger.warning("❌ Nie udało się wczytać pliku %s przy użyciu dostępnych kodowań.", file_path)
            return

        if df1.shape[1] < TWO:
            logger.warning("⚠️ Pomiń: %s, za mało kolumn", file_path)
            return

            station_col = df1.columns[0]  # Kod stacji

        # Grupowanie według ID stacji
        for station_id, station_data in df1.groupby(station_col):
            if station_data.empty:
                continue

            self._save_station_data(station_id, station_data, file_path)

    def _save_station_data(self, station_id: str, station_data: pd.DataFrame, source_file: Path) -> None:
        """Zapisuje dane dla konkretnej stacji w osobnym pliku CSV."""
        try:
            # Tworzymy unikalną nazwę pliku na podstawie ID i nazwy źródłowego pliku
            station_file = SEPARATED_DIR / f"{station_id}_{source_file.stem}.csv"

            # Usuwamy pierwsze dwie kolumny (kod i nazwa stacji)
            num_cols = station_data.shape[1]
            station_data = station_data.iloc[:, 1:].copy() if num_cols > TWO else pd.DataFrame()

            # Zamieniamy statusy "8" i "9" na brakujące wartości
            station_data = station_data.replace({"8": None, "9": None})

            # Zapisywanie do pliku, tylko jeśli są jakieś dane
            if not station_data.empty:
                station_data.to_csv(station_file, index=False, header=False, encoding="utf-8")
                logger.info("✅ Zapisano: %s", station_file)
            else:
                logger.warning("⚠️ Pomiń: %s, brak danych do zapisania", station_file)

        except (OSError, ValueError):
            logger.exception("Błąd podczas zapisu %s", station_file)


if __name__ == "__main__":
    handler = IMGWDataHandler()
    handler.divide_downloaded()
