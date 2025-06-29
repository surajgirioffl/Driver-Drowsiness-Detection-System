"""
@file: video.py
@author: Suraj Kumar Giri
@description: This module provides functions to handle video capture and processing.
@init-date: 29th June 2025 
@last-modified: 29th June 2025
"""

from typing import Dict
import cv2 as cv
from cv2_enumerate_cameras import enumerate_cameras


# Source: https://stackoverflow.com/a/79294170/15565334
# Source: https://pypi.org/project/cv2-enumerate-cameras/
def list_available_cameras() -> Dict[int, str]:
    """
    List available cameras using cv2_enumerate_cameras package.
    :return: Dictionary with camera indices as keys and camera names as values.
    """
    # CAP_MSMF is a specific backend that utilizes Microsoft Media Foundation, a framework in Windows for processing digital media.
    available_cameras = {}  # Dictionary to store available cameras
    # Enumerate cameras using the cv2_enumerate_cameras package
    for camera_info in enumerate_cameras(cv.CAP_MSMF):
        available_cameras[camera_info.index] = camera_info.name
    return available_cameras


if __name__ == "__main__":
    print("Available cameras:", list_available_cameras())
