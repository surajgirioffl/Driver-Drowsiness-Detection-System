"""
@file: detector.py
@author: Suraj Kumar Giri
@description: This module provides functions to detect drowsiness in a video stream.
@init-date: 30th June 2025
@last-modified: 30th June 2025
"""

from typing import List, Dict, Any, Tuple
import mediapipe as mp
import mediapipe.python.solutions.face_mesh as mp_face_mesh
import mediapipe.python.solutions.drawing_utils as mp_drawing
import cv2 as cv
from PIL.Image import Image


class FaceDetector:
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

    def get_eye_landmarks(
        self, image, image_width: int, image_height: int
    ) -> Tuple[Image, List[Dict[str, Any]], List[Dict[str, Any]]] | None:
        """
        Get eye landmarks from the input image.
        This function also draws the eye landmarks on the image for visualization.

        :param image: Input image in RGB format.
        :return: List of eye landmarks if detected, otherwise None.
        """
        landmarks = self.__get_all_landmarks(image)  # Landmarks for the first face detected
        if not landmarks:
            return None

        # Extracting specific landmarks for the eyes for Eye Aspect Ratio (EAR) calculation
        LEFT_EYE_INDEXES: List[int] = [33, 160, 158, 133, 153, 144]
        RIGHT_EYE_INDEXES: List[int] = [362, 385, 387, 263, 373, 380]

        left_eye_landmarks: List[Dict] = [landmarks[index] for index in LEFT_EYE_INDEXES]
        right_eye_landmarks: List[Dict] = [landmarks[index] for index in RIGHT_EYE_INDEXES]

        # dictionary contains x, y and z coordinates of each landmark
        # We will skip the z coordinate as it is not needed for 2D eye tracking
        # Note that: the landmarks are in normalized form (0 to 1), so we need to convert them to pixel coordinates.
        # In normalized form, whole image is considered as 1x1, so we need to multiply by image width and height to get pixel coordinates.
        # Converting normalized coordinates to pixel coordinates
        left_eye_landmarks_px = []
        for lm_dict in left_eye_landmarks:
            x, y = int(lm_dict.x * image_width), int(lm_dict.y * image_height)
            cv.circle(image, center=(x, y), radius=2, color=(0, 255, 0), thickness=2)  # Draw the landmark on the image for visualization
            left_eye_landmarks_px.append((x, y))

        right_eye_landmarks_px = []
        for lm_dict in right_eye_landmarks:
            x, y = int(lm_dict.x * image_width), int(lm_dict.y * image_height)
            cv.circle(image, center=(x, y), radius=2, color=(0, 255, 0), thickness=2)  # Draw the landmark on the image for visualization
            right_eye_landmarks_px.append((x, y))
        return image, left_eye_landmarks_px, right_eye_landmarks_px


class DrowsinessDetector:
    def __init__(self) -> None:
        pass

    def __calculate_euclidean_distance(self, point1: tuple, point2: tuple) -> float:
        """
        Calculate the Euclidean distance between two points.
        :param point1: Tuple containing the x and y coordinates of the first point. Like (x1, y1)
        :param point2: Tuple containing the x and y coordinates of the second point. Like (x2, y2)
        :return: The Euclidean distance between the two points.
        """
        # It is the formula to calculate the distance between two points in a 2D space.
        # distance = sqrt((x2 - x1)² + (y2 - y1)²)
        x1, y1 = point1
        x2, y2 = point2
        return ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5  # **0.5 is the same as sqrt() (square root


if __name__ == "__main__":
    # Example usage of the Detector class
    detector = FaceDetector()
    print("Detector initialized successfully.")
