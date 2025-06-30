"""
@file: detector.py
@author: Suraj Kumar Giri
@description: This module provides functions to detect drowsiness in a video stream.
@init-date: 30th June 2025
@last-modified: 30th June 2025
"""

from typing import List, Dict, Any
import mediapipe as mp
import mediapipe.python.solutions.face_mesh as mp_face_mesh
import mediapipe.python.solutions.drawing_utils as mp_drawing
import cv2 as cv


class Detector:
    def __init__(self) -> None:
        # Initialize the MediaPipe FaceMesh class
        self.face_mesh = mp_face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1, refine_landmarks=True)

    def __get_all_landmarks(self, image) -> List[Dict] | None:
        """
        Detect facial landmarks in the given image.
        This function uses MediaPipe FaceMesh to detect facial landmarks in the input image.
        Total 468 landmarks are detected.
        See this: https://miro.medium.com/v2/resize:fit:1400/format:webp/1*3Nnq0vgfnQx1JiDgDePt9g.jpeg
        Source: https://kh-monib.medium.com/title-gaze-tracking-with-opencv-and-mediapipe-318ac0c9c2c3

        :param image: Input image in RGB format. It must be a NumPy RGB image
        :return: List of facial landmarks if detected, otherwise None.
        """
        # Process the image and get the results
        # image.flags.writeable = False  # Make the image read-only to improve performance
        results = self.face_mesh.process(image)
        # Result contains list of faces, where each face contains 468 landmark points.
        # results contains landmarks data and metadata
        if landmarks := results.multi_face_landmarks:
            return landmarks[0].landmark  # List of all 468 landmarks for the first face detected
            # Landmarks[0] returns a dictionary
        return None
