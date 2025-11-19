"""Moduł zawierający ścieżki do katalogów wykorzystywanych w projekcie.

Ten plik definiuje stałe, które zawierają ścieżki do różnych katalogów, takich jak katalog danych, katalog pobranych
plików, itp.

"""

from __future__ import annotations

from pathlib import Path

# Główny katalog projektu
BASE_DIR: Path = Path(__file__).resolve().parent.parent

# Ścieżki do różnych katalogów
DATA_DIR: Path = BASE_DIR / "data"
DOWNLOADED_DIR: Path = DATA_DIR / "downloaded"
KLIMAT_DIR: Path = DOWNLOADED_DIR / "klimat"
OPAD_DIR: Path = DOWNLOADED_DIR / "opad"
SYNOP_DIR: Path = DOWNLOADED_DIR / "synop"


directories: list[Path] = [DATA_DIR, DOWNLOADED_DIR, KLIMAT_DIR, OPAD_DIR, SYNOP_DIR]

# Tworzymy foldery, jeśli nie istnieją
for directory in directories:
    directory.mkdir(parents=True, exist_ok=True)
