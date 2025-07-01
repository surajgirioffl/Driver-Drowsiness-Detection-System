"""
@file: utils/alarm.py
@author: Suraj Kumar Giri
@description: This module provides functions to handle alarm, alert and sound notifications for drowsiness detection.
@init-date: 1st July 2025
@last-modified: 1st July 2025
"""

from pygame import mixer


class Alarm:
    def __init__(self, sound_file_path: str = "static/1.mp3") -> None:
        """
        Initialize the Alarm class.
        """
        self.is_playing = False
        mixer.init()  # Initialize the mixer module
        self.alert_sound = mixer.Sound(sound_file_path)
