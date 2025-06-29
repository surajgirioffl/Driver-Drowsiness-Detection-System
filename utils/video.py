"""
@file: video.py
@author: Suraj Kumar Giri
@description: This module provides functions to handle video capture and processing.
@init-date: 29th June 2025 
@last-modified: 29th June 2025
"""

import cv2 as cv


def list_available_cameras(try_count=10):
    """
    List available cameras by trying to open camera indices from 0 to 9.
    :return: List of indices of available cameras.
    """
    available_cameras = []
    for i in range(try_count):
        camera = cv.VideoCapture(i)
        if camera.read()[0]:
            camera.release()
            available_cameras.append(i)
    return available_cameras


if __name__ == "__main__":
    print("Available cameras:", list_available_cameras())
