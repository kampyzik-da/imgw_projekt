from __future__ import annotations

from meteopy.stats.imgw_statistics import IMGWStatistics


def generate_summary(category: str, start: str, end: str) -> None:
    stats = IMGWStatistics()
    stats.calculate_stats(category, [], start, end)
