from __future__ import annotations  # Ensure this is at the top

from meteopy.eda.imgw_eda_visualizer import IMGWDataVisualizer
from meteopy.stats.imgw_statistics import IMGWStatistics
from meteopy.utils.log_utils import get_logger  # Ensure this is added

logger = get_logger(__name__)  # Assuming get_logger is used


def run_full_analysis(
    category: str = "temperatura",
    start_date: str = "2023.01.01",
    end_date: str = "2023.12.31",
    station_ids: list[str] | None = None,
) -> None:
    logger.info("🔍 Rozpoczynam pełną analizę...")

    stats = IMGWStatistics()
    visualizer = IMGWDataVisualizer()

    stats.calculate_stats(category, station_ids, start_date, end_date)
    visualizer.plot_time_series(station_ids, category, start_date, end_date)

    logger.info("✅ Analiza zakończona!")
