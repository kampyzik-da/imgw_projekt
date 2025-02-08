"""Moduł zawierający funkcję do konfiguracji loggera.

Ten plik definiuje funkcję `get_logger`, która konfiguruje logger do rejestrowania
informacji w aplikacji, umożliwiając rejestrowanie zdarzeń w systemie.

"""

from __future__ import annotations

import logging


def get_logger(name: str) -> logging.Logger:
    """Tworzy i konfiguruje logger dla danego modułu.

    Parametry:
        name (str): Nazwa loggera, zazwyczaj __name__ (nazwa modułu).

    Zwraca:
        logging.Logger: Skonfigurowany obiekt loggera.

    """
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    if not logger.hasHandlers():  # Avoid adding multiple handlers
        formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")

        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)

        logger.addHandler(console_handler)

    return logger
