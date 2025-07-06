"""
@file: detection_modes.py
@author: Suraj Kumar Giri
@description: This module provides functionalities related to different detection modes (Use different packages and integrate their functionalities).
@init-date: 06th July 2025
@last-modified: 06th July 2025
"""

import joblib
from app import App
from typing import Tuple, Dict, List


class ThresholdBasedDetectionMode:
    def __init__(self, app: App, threshold=0.2):
        self.threshold = threshold
        self.app = app

    def detect_eye_state(self, features: dict) -> Dict[str, str]:
        """
        Detects the eye state based on the provided features and threshold.
        Returns three values: (is_drowsy, eye_status, driver_state)

        :param features: Dictionary containing feature values.
        :return: Dictionary containing:
                    * is_drowsy: Boolean indicating if the driver is drowsy. True if drowsy (both eyes closed), False otherwise.
                    * eye_status: String representing the eye status. "Both Closed", "Left Closed", "Right Closed", or "Both Open".
                    * "Drowsy" or "Awake" or "Left Blink" or "Right Blink" in the driver state. [driver_state]
        """
        is_left_closed = self.app.drowsiness_detector.is_eye_closed(features["left_ear"], self.threshold)
        is_right_closed = self.app.drowsiness_detector.is_eye_closed(features["right_ear"], self.threshold)
        result_dict = {}
        if is_left_closed and is_right_closed:
            result_dict["is_drowsy"] = True
            result_dict["eye_status"] = "Both Closed"
            result_dict["driver_state"] = "Drowsy"
            # self.handle_drowsy_state()
        elif is_left_closed:
            result_dict["is_drowsy"] = False
            result_dict["eye_status"] = "Left Closed"
            result_dict["driver_state"] = "Left Blink"
            # self.handle_awake_state()  # Reset drowsiness state if only one eye is closed
        elif is_right_closed:
            result_dict["is_drowsy"] = False
            result_dict["eye_status"] = "Right Closed"
            result_dict["driver_state"] = "Right Blink"
            # self.handle_awake_state()  # Reset drowsiness state if only one eye is closed
        else:
            result_dict["is_drowsy"] = False
            result_dict["eye_status"] = "Both Open"
            result_dict["driver_state"] = "Awake"
            # self.handle_awake_state()  # Reset drowsiness state if both eyes are open

        return result_dict


class AiModelDetectionMode:
    def __init__(self, app: App, model_path: str, predictors: List | Tuple):
        self.app = app
        self.ai_model = joblib.load(model_path)
        self.predictors = predictors

        # self.person_state_label.config(text="AI Drowsy" if topi else "AI Awake", fg="red" if topi else "green")

    def detect_eye_state(self, features: dict) -> Dict[str, str]:
        """
        Detects the eye state based on the prediction by AI model.
        Returns three values: (is_drowsy, eye_status, driver_state)

        :param features: Dictionary containing feature values.
        :return: Dictionary containing:
                    * is_drowsy: Boolean indicating if the driver is drowsy. True if drowsy (both eyes closed), False otherwise.
                    * eye_status: String representing the eye status. "Closed" or "Open"
                    * driver_state: "Drowsy" or "Awake" in eye status label
        """
        predictors_values = [features[predictor] for predictor in self.predictors]
        is_drowsy = self.ai_model.predict([[*predictors_values]])[0]
        result_dict = {}
        if is_drowsy:
            result_dict["is_drowsy"] = True
            result_dict["eye_status"] = "Closed"
            result_dict["driver_state"] = "Drowsy"
        else:
            result_dict["is_drowsy"] = False
            result_dict["eye_status"] = "Open"
            result_dict["driver_state"] = "Awake"

        return result_dict


class FuzzyMlDetectionMode:
    pass
