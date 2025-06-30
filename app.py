"""
@file: app.py
@author: Suraj Kumar Giri
@description: This is the main entry point for the application.
@init-date: 28th June 2025
@last-modified: 28th June 2025
"""

import os
import logging
import gui


def config_logging():
    """
    Configure logging settings for the application.
    Logs will be stored in 'appdata/app.log'.
    """
    os.makedirs("appdata", exist_ok=True)  # Create appdata directory if it doesn't exist
    # Configure logging to write to a file with DEBUG level
    logging.basicConfig(
        filename="appdata/app.log",
        level=logging.DEBUG,
        format="%(asctime)s - %(levelname)s - %(message)s",
    )


if __name__ == "__main__":
    config_logging()
    gui.main()  # Start the GUI application
