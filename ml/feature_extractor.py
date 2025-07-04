"""
@file: feature_extractor.py
@brief: This module provides functions to extract features/attributes from image wrt driver drowsiness detection system and store them in sqlite database.
@author: Suraj Kumar Giri
@init-date: 4th July 2025
@last-modified: 4th July 2025
"""

import os
import sqlite3 as sqlite
import sys
import cv2 as cv
from typing import List, Dict, Any

CURRENT_DIR = os.path.dirname(__file__)
if __name__ == "__main__":
    sys.path.append(os.getcwd())
    from utils import detector
else:
    from utils import detector


class Extractor:
    def __init__(self):
        self.face_detector = detector.FaceDetector()
        self.drowsiness_detector = detector.DrowsinessDetector()
        self.db_path = os.path.join(CURRENT_DIR, "datasets.db")
        self.conn = sqlite.connect(self.db_path)
        self.cursor = self.conn.cursor()

    def __del__(self):
        self.conn.commit()
        self.conn.close()
