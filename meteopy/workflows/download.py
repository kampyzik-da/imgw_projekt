from __future__ import annotations

from meteopy.data_fetchers.imgw_fetcher import IMGWDataFetcher


def download_data(category: str, year: int) -> None:
    fetcher = IMGWDataFetcher()
    fetcher.download_file(category, year)
