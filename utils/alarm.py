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

    def play_sound(self, loop: bool = True, volume: float = 0.5) -> None:
        """
        Play the sound file.

        :param loop: If True, the sound will loop indefinitely until stopped.
        :param volume: Volume level for the sound, default is 0.5 (50%). Must be between 0.0(min) and 1.0(max)
        :return: None
        """
        self.alert_sound.set_volume(volume)  # Set the volume level
        if loop:
            self.alert_sound.play(loops=-1)  # Loop indefinitely
        else:
            self.alert_sound.play()
        self.is_playing = True

    def stop_sound(self) -> None:
        """
        Stop the sound that is currently playing.
        :return: None
        """
        if self.is_playing:
            self.alert_sound.stop()
            self.is_playing = False
