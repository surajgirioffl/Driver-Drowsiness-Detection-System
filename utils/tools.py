"""
@file: utils/tools.py
@author: Suraj Kumar Giri
@description: This module contains utility functions(tools) for the application.
@init-date: 06th July 2025
@last-modified: 06th July 2025
"""

import json
import logging
import os
from typing import Dict


def load_json(file_path: str) -> dict:
    """
    Load data from a JSON file.
    :param file_path: Path to the JSON file.
    :return: Data loaded from the JSON file as a dictionary.
    """
    if not os.path.exists(file_path):
        logging.error(f"File not found: {file_path}")
        return {}
    return json.load(open(file=file_path))


def save_to_json(data: Dict, file_path: str) -> None:
    """
    Save data to a JSON file.
    :param data: Data to be saved in JSON format.
    :param file_path: Path to the JSON file where data will be saved.
    :return: None
    """
    with open(file_path, "w") as file:
        json.dump(data, file, indent=4)


def config_logging(dir_path: str = "appdata", file_name: str = "app.log") -> None:
    """
    Configure logging settings for the application.
    :param dir_path: Directory where the log file will be stored.
    :param file_name: Name of the log file.
    :return: None
    """
    os.makedirs("appdata", exist_ok=True)  # Create appdata directory if it doesn't exist
    # Configure logging to write to a file with DEBUG level
    logging.basicConfig(
        filename="appdata/app.log",
        level=logging.DEBUG,
        format="%(asctime)s - %(levelname)s - %(message)s",
    )
