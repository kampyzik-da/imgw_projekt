from __future__ import annotations

import click

from meteopy.workflows.basic_summary import generate_summary
from meteopy.workflows.download import download_data
from meteopy.workflows.full_analysis import run_full_analysis


@click.group()
def cli() -> None:
    """Główne wejście do narzędzia CLI."""


@cli.command()
@click.option(
    "--category",
    type=click.Choice(["klimat", "opad", "synop"]),
    required=True,
    help="Kategoria danych do pobrania.",
)
@click.option("--year", type=int, required=True, help="Rok danych do pobrania.")
def download(category: str, year: int) -> None:
    """Pobiera dane z IMGW."""
    download_data(category, year)


@cli.command()
@click.option(
    "--category",
    type=click.Choice(["temperatura", "opady"]),
    required=True,
    help="Kategoria do analizy.",
)
@click.option("--start", type=str, required=True, help="Data początkowa w formacie YYYY.MM.DD.")
@click.option("--end", type=str, required=True, help="Data końcowa w formacie YYYY.MM.DD.")
def summary(category: str, start: str, end: str) -> None:
    """Generuje podstawowe statystyki."""
    generate_summary(category, start, end)


@cli.command()
def full_analysis() -> None:
    """Wykonuje pełną analizę danych IMGW."""
    run_full_analysis()


if __name__ == "__main__":
    cli()
