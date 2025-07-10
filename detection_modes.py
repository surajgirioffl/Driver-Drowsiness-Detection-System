"""
@file: detection_modes.py
@author: Suraj Kumar Giri
@description: This module provides functionalities related to different detection modes (Use different packages and integrate their functionalities).
@init-date: 06th July 2025
@last-modified: 11th July 2025
"""

import joblib
from app import App
from typing import Tuple, Dict, List
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl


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
    def __init__(self, drowsiness_percentage_threshold: float = 70, little_drowsiness_threshold: float = 50) -> None:
        """
        Initialize the FuzzyMlDetectionMode class with all the necessary parameters and setup.

        :param drowsiness_percentage_threshold: The threshold value for drowsiness percentage.
            * If the drowsiness percentage is above this threshold, the driver is considered drowsy otherwise not.
        :param little_drowsiness_threshold: The threshold value for little drowsiness percentage.
            * If the drowsiness percentage is above this threshold but below the drowsiness_percentage_threshold, the driver is considered little drowsy.
            * i.e eyes are partially closed
        """
        self.drowsiness_percentage_threshold = drowsiness_percentage_threshold
        self.little_drowsiness_threshold = little_drowsiness_threshold

        # Universe of discourse i.e set of all possible values for EAR
        EAR_set = np.arange(0, 0.51, 0.01)  # From  0.0 to 0.5
        # Universe of dicourse for drowsiness
        drowsiness_set = np.arange(1, 101, 1)  # From 1 to 100 (%)

        # Defining fuzzy variables
        self.ear = ctrl.Antecedent(EAR_set, "EAR")
        self.drowsiness = ctrl.Consequent(drowsiness_set, "Drowsiness")

        self.__create_membership_functions()  # Create membership functions for EAR and Drowsiness
        self.__define_and_group_rules()  # Define and group rules for the fuzzy system

    def __create_membership_functions(self):
        """
        Create membership functions for the EAR and Drowsiness fuzzy variables.
        This function defines the fuzzy sets for EAR (low, medium, high) and Drowsiness (normal, little_drowsy, drowsy).

        :return: None
        """
        # We will create a triangular membership function as our system matches with it
        # For EAR
        # 2nd Arg: (left_value_at_membership_is_0%, value_at_membership_is_100%, right_value_at_membership_is_0%)
        self.ear["low"] = fuzz.trimf(self.ear.universe, [0, 0, 0.25])
        self.ear["medium"] = fuzz.trimf(self.ear.universe, [0.20, 0.30, 0.35])
        self.ear["high"] = fuzz.trimf(self.ear.universe, [0.30, 0.4, 0.5])

        # For Drowsiness
        self.drowsiness["normal"] = fuzz.trimf(self.drowsiness.universe, [0, 0, 30])
        self.drowsiness["little_drowsy"] = fuzz.trimf(self.drowsiness.universe, [20, 50, 70])
        self.drowsiness["drowsy"] = fuzz.trimf(self.drowsiness.universe, [60, 100, 100])

    def __define_and_group_rules(self):
        """
        Define and group rules for the fuzzy control system.
        Also, create a simulation instance of the control system to test with real input.

        :return: None
        """
        rule1 = ctrl.Rule(self.ear["low"], self.drowsiness["drowsy"])  # means if ear(Antecedent) is low then Consequent will drowsy
        rule2 = ctrl.Rule(self.ear["medium"], self.drowsiness["little_drowsy"])
        rule3 = ctrl.Rule(self.ear["high"], self.drowsiness["normal"])

        #  Grouping All rules (Creating control system)
        # Feeding all rules
        # Similar as creating the brain of Fuzzy AI
        drowsiness_control = ctrl.ControlSystem([rule1, rule2, rule3])

        ## Creating an simulation instance of control system to test with real input
        self.drowsiness_simulator = ctrl.ControlSystemSimulation(drowsiness_control)

    def get_drowsiness_percentage(self, ear: float) -> float:
        """
        Get drowsiness percentage based on EAR value using fuzzy logic.

        :param ear: Eye Aspect Ratio (EAR) value.
        :return: Drowsiness percentage as a float.
        """
        self.drowsiness_simulator.reset()  # Reset the simulation instance before each computation to avoid last face KeyError 'Drowsiness'
        self.drowsiness_simulator.input["EAR"] = ear
        self.drowsiness_simulator.compute()
        return self.drowsiness_simulator.output["Drowsiness"]

    def detect_eye_state(self, features: dict) -> Dict[str, str]:
        """
        Detects the eye state based on the provided features using fuzzy logic.
        Returns three values: (is_drowsy, eye_status, driver_state)

        :param features: Dictionary containing feature values.
        :return: Dictionary containing:
                    * is_drowsy: Boolean indicating if the driver is drowsy. True if drowsy (both eyes closed), False otherwise.
                    * eye_status: String representing the eye status. "Normal", "Little Drowsy", or "Drowsy"
                    * driver_state: % of drowsiness in the driver state. [driver_state]
        """
        left_drowsiness_percentage = self.get_drowsiness_percentage(features["left_ear"])
        right_drowsiness_percentage = self.get_drowsiness_percentage(features["right_ear"])
        avg_percentage = (left_drowsiness_percentage + right_drowsiness_percentage) / 2
        result = {}

        if (
            left_drowsiness_percentage > self.drowsiness_percentage_threshold
            and right_drowsiness_percentage > self.drowsiness_percentage_threshold
        ):
            result["is_drowsy"] = True
            result["eye_status"] = "Both Closed"
            result["driver_state"] = f"Avg {round(avg_percentage)}% Drowsy"
        elif left_drowsiness_percentage > self.drowsiness_percentage_threshold:
            result["is_drowsy"] = False
            result["eye_status"] = "Left Closed"
            result["driver_state"] = f"L {round(left_drowsiness_percentage)}% Drowsy"
        elif right_drowsiness_percentage > self.drowsiness_percentage_threshold:
            result["is_drowsy"] = False
            result["eye_status"] = "Right Closed"
            result["driver_state"] = f"R {round(right_drowsiness_percentage)}% Drowsy"
        elif (
            left_drowsiness_percentage > self.little_drowsiness_threshold and right_drowsiness_percentage > self.little_drowsiness_threshold
        ):
            result["is_drowsy"] = False
            result["eye_status"] = "Both SemiClosed"
            result["driver_state"] = f"Avg {round(avg_percentage)}% Drowsy"
        elif left_drowsiness_percentage > self.little_drowsiness_threshold:
            result["is_drowsy"] = False
            result["eye_status"] = "Left SemiClosed"
            result["driver_state"] = f"L {round(left_drowsiness_percentage)}% Drowsy"
        elif right_drowsiness_percentage > self.little_drowsiness_threshold:
            result["is_drowsy"] = False
            result["eye_status"] = "Right SemiClosed"
            result["driver_state"] = f"R {round(right_drowsiness_percentage)}% Drowsy"
        else:
            result["is_drowsy"] = False
            result["eye_status"] = "Both Open"
            result["driver_state"] = "Awake" + f" {100-avg_percentage:.2f}%"  # Avg
        return result
