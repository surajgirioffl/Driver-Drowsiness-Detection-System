"""
@file: feature_extractor.py
@brief: This module provides functions to extract features/attributes from image wrt driver drowsiness detection system and store them in sqlite database.
@author: Suraj Kumar Giri
@init-date: 4th July 2025
@last-modified: 7th July 2025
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
        self.__create_table()  # Create table if it does not exist

    def __del__(self):
        self.conn.commit()
        self.conn.close()

    def __create_table(self) -> None:
        """
        Create a table in the database to store the extracted features.
        """
        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS face_features(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                left_ear REAL NOT NULL,
                right_ear REAL NOT NULL,
                avg_ear REAL NOT NULL,
                eye_distance_ratio REAL NOT NULL,
                left_eye_area_ratio REAL NOT NULL,
                right_eye_area_ratio REAL NOT NULL,
                face_bbox_ratio REAL NOT NULL,
                face_rotation_angle REAL NOT NULL,
                is_drowsy INTEGER NOT NULL
            )
        """
        )
        self.conn.commit()

    def insert(self, data_dict: dict) -> None:
        try:
            self.cursor.execute(
                """
                INSERT INTO face_features(
                    left_ear, right_ear, avg_ear, eye_distance_ratio, left_eye_area_ratio, right_eye_area_ratio, face_bbox_ratio, face_rotation_angle, is_drowsy
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    data_dict["left_ear"],
                    data_dict["right_ear"],
                    data_dict["avg_ear"],
                    data_dict["eye_distance_ratio"],
                    data_dict["left_eye_area_ratio"],
                    data_dict["right_eye_area_ratio"],
                    data_dict["face_bbox_ratio"],
                    data_dict["face_rotation_angle"],
                    data_dict["is_drowsy"],
                ),
            )
            self.conn.commit()
        except Exception as e:
            print(f"Error: {e}")

    def load_image(self, image_path: str) -> cv.Mat:
        """
        Load image from the given path.

        :param image_path: Path to the image file.
        :return: OpenCV Mat object representing the loaded image. (Numpy array)
        """
        image = cv.imread(image_path)
        # it returns image in BGR format
        # converting to RGB format
        image_rgb = cv.cvtColor(image, cv.COLOR_BGR2RGB)
        return image_rgb

    def extract_features(self, image_path: str, is_drowsy: bool) -> None | dict:
        """
        Extract features from the given image.

        :param image_path: Path to the image file.
        :param is_drowsy: Whether the driver is drowsy or not.
        :return: Dictionary containing the extracted features. None if no face is detected or image does not exist.
        """
        if not os.path.exists(image_path):
            return None

        image = self.load_image(image_path)
        height = image.shape[0]
        width = image.shape[1]
        landmarks: List[Dict] | None = self.face_detector.get_all_landmarks(image)
        if not landmarks:
            return None

        bbox_attributes = self.face_detector.get_all_bbox_attributes(landmarks, width, height)
        data_dict = {}  # to insert into database

        # Fetching both eye coordinates in pixels (For different points in eye)
        left_eye_landmarks_px, right_eye_landmarks_px = self.face_detector.get_eye_landmarks_without_drawing(landmarks, width, height)

        data_dict["left_ear"] = self.drowsiness_detector.calculate_eye_aspect_ratio(left_eye_landmarks_px)
        data_dict["right_ear"] = self.drowsiness_detector.calculate_eye_aspect_ratio(right_eye_landmarks_px)
        data_dict["avg_ear"] = (data_dict["left_ear"] + data_dict["right_ear"]) / 2.0
        left_eye_center = self.face_detector.get_center_of_eye(left_eye_landmarks_px)
        right_eye_center = self.face_detector.get_center_of_eye(right_eye_landmarks_px)
        eye_distance = self.face_detector.fetch_eye_distance(left_eye_center, right_eye_center)
        data_dict["eye_distance_ratio"] = eye_distance / bbox_attributes["width"]
        data_dict["left_eye_area_ratio"] = self.face_detector.get_eye_area(left_eye_landmarks_px) / bbox_attributes["area"]
        data_dict["right_eye_area_ratio"] = self.face_detector.get_eye_area(right_eye_landmarks_px) / bbox_attributes["area"]
        data_dict["face_bbox_ratio"] = self.face_detector.get_face_bbox_ratio(bbox_attributes["area"], width, height)
        data_dict["face_rotation_angle"] = self.face_detector.calculate_face_rotation_angle(left_eye_center, right_eye_center)
        data_dict["is_drowsy"] = is_drowsy
        return data_dict

    def extract_features_for_prediction(self, image) -> None | dict:
        """
        Extract features from the given image for prediction purposes.
        Image should be frame captured from camera in RGB format.
        It must be a numpy array or OpenCV Mat object.
        This function is only for prediction purpose. So, it only return independent features/predictors.

        :param image: Image in RGB format (numpy array or OpenCV Mat object).
        :return: Dictionary containing the extracted features. None if no face is detected.
        """
        height = image.shape[0]
        width = image.shape[1]
        landmarks: List[Dict] | None = self.face_detector.get_all_landmarks(image)
        if not landmarks:
            return None

        bbox_attributes = self.face_detector.get_all_bbox_attributes(landmarks, width, height)
        data_dict = {}  # to insert into database

        # Fetching both eye coordinates in pixels (For different points in eye)
        left_eye_landmarks_px, right_eye_landmarks_px = self.face_detector.get_eye_landmarks_without_drawing(landmarks, width, height)

        data_dict["left_ear"] = self.drowsiness_detector.calculate_eye_aspect_ratio(left_eye_landmarks_px)
        data_dict["right_ear"] = self.drowsiness_detector.calculate_eye_aspect_ratio(right_eye_landmarks_px)
        data_dict["avg_ear"] = (data_dict["left_ear"] + data_dict["right_ear"]) / 2.0
        left_eye_center = self.face_detector.get_center_of_eye(left_eye_landmarks_px)
        right_eye_center = self.face_detector.get_center_of_eye(right_eye_landmarks_px)
        eye_distance = self.face_detector.fetch_eye_distance(left_eye_center, right_eye_center)
        data_dict["eye_distance_ratio"] = eye_distance / bbox_attributes["width"]
        data_dict["left_eye_area_ratio"] = self.face_detector.get_eye_area(left_eye_landmarks_px) / bbox_attributes["area"]
        data_dict["right_eye_area_ratio"] = self.face_detector.get_eye_area(right_eye_landmarks_px) / bbox_attributes["area"]
        data_dict["face_bbox_ratio"] = self.face_detector.get_face_bbox_ratio(bbox_attributes["area"], width, height)
        data_dict["face_rotation_angle"] = self.face_detector.calculate_face_rotation_angle(left_eye_center, right_eye_center)
        return data_dict

    def extract_all_possible_features(self, image) -> None | dict:
        """
        Extract features from the given image for general purpose.
        Image should be frame captured from camera in RGB format.
        It must be a numpy array or OpenCV Mat object.

        :param image: Image in RGB format (numpy array or OpenCV Mat object).
        :return: Dictionary containing the extracted features and other attributes. None if no face is detected.
                    * Must use return_dict["features"] to access the features.
        """
        height = image.shape[0]
        width = image.shape[1]
        landmarks: List[Dict] | None = self.face_detector.get_all_landmarks(image)
        if not landmarks:
            return None

        bbox_attributes = self.face_detector.get_all_bbox_attributes(landmarks, width, height)
        data_dict = {}
        features = {}  # To store all features only
        data_dict["features"] = features  # Store features in the final dictionary
        data_dict["all_landmarks"] = landmarks  # To store all landmarks
        data_dict["bbox_attributes"] = bbox_attributes  # To store all bbox attributes

        # Fetching both eye coordinates in pixels (For different points in eye)
        left_eye_landmarks_px, right_eye_landmarks_px = self.face_detector.get_eye_landmarks_without_drawing(landmarks, width, height)
        data_dict["left_eye_landmarks_px"] = left_eye_landmarks_px  # to store left eye landmarks in pixels
        data_dict["right_eye_landmarks_px"] = right_eye_landmarks_px

        features["left_ear"] = self.drowsiness_detector.calculate_eye_aspect_ratio(left_eye_landmarks_px)
        features["right_ear"] = self.drowsiness_detector.calculate_eye_aspect_ratio(right_eye_landmarks_px)
        features["avg_ear"] = (features["left_ear"] + features["right_ear"]) / 2.0
        left_eye_center = self.face_detector.get_center_of_eye(left_eye_landmarks_px)
        right_eye_center = self.face_detector.get_center_of_eye(right_eye_landmarks_px)
        features["eye_distance"] = self.face_detector.fetch_eye_distance(left_eye_center, right_eye_center)
        features["eye_distance_ratio"] = features["eye_distance"] / bbox_attributes["width"]
        features["left_eye_area"] = self.face_detector.get_eye_area(left_eye_landmarks_px)
        features["left_eye_area_ratio"] = features["left_eye_area"] / bbox_attributes["area"]
        features["right_eye_area"] = self.face_detector.get_eye_area(right_eye_landmarks_px)
        features["right_eye_area_ratio"] = features["right_eye_area"] / bbox_attributes["area"]
        features["face_bbox_area"] = bbox_attributes["area"]
        features["face_bbox_ratio"] = self.face_detector.get_face_bbox_ratio(bbox_attributes["area"], width, height)
        features["face_rotation_angle"] = self.face_detector.calculate_face_rotation_angle(left_eye_center, right_eye_center)
        return data_dict


def main():
    extractor = Extractor()
    # VVI - Don't mix up
    awake_dir = os.path.join(CURRENT_DIR, "datasets/data_source/awake")
    awake_files = os.listdir(awake_dir)
    total_files = len(awake_files)
    for i, file in enumerate(awake_files):
        image_path = os.path.join(awake_dir, file)
        data_dict = extractor.extract_features(image_path, is_drowsy=False)  # False means awake
        if data_dict:
            extractor.insert(data_dict)
        else:
            print(f"No face detected in {image_path}")
        print(f"Progress A: {i + 1}/{total_files}")

    drowsy_dir = os.path.join(CURRENT_DIR, "datasets/data_source/drowsy")
    drowsy_files = os.listdir(drowsy_dir)
    total_files = len(drowsy_files)
    for i, file in enumerate(drowsy_files):
        image_path = os.path.join(drowsy_dir, file)
        data_dict = extractor.extract_features(image_path, is_drowsy=True)  # True means drowsy
        if data_dict:
            extractor.insert(data_dict)
        else:
            print(f"No face detected in {image_path}")
        print(f"Progress B: {i + 1}/{total_files}")


if __name__ == "__main__":
    main()
