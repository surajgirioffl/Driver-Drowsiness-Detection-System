"""
@file: app.py
@author: Suraj Kumar Giri
@description: This is the main entry point for the application and contains the main logic of the application. Responsible for integrating various packages/modules and executing the main functionality.
@init-date: 28th June 2025
@last-modified: 09th July 2025
"""

from time import time
from typing import List
import tkinter as tk
from tkinter import ttk
import cv2 as cv
from PIL import ImageTk, Image
from utils import video
from utils.detector import FaceDetector, DrowsinessDetector
from utils.alarm import Alarm
from typing import Dict, List, Tuple, Any
import logging
from gui.layout import ApplicationUI
from utils import tools
import detection_modes
from ml.feature_extractor import Extractor


class App:
    def __init__(self):
        self.frame_capture_interval = 2  # Interval in milliseconds to capture frame (default is 2ms)
        self.face_detector = FaceDetector()  # Initialize the Face detector
        self.drowsiness_detector = DrowsinessDetector()  # Initialize the Drowsiness detector
        self.feature_extractor = Extractor()  # Initialize the Feature Extractor
        self.is_drowsy = False  # Flag to indicate if the driver is drowsy
        self.drowsiness_start_time = None  # Time when drowsiness started
        self.alarm = Alarm()  # Initialize the Alarm class for sound notifications

        self.app_metadata = tools.load_json("metadata.json")  # application configurations
        self.settings = tools.load_json("settings.json")  # User's settings for the application
        if not self.settings:
            self.settings = self.app_metadata["default_settings"]  # Load default settings if settings.json is empty or not found
            tools.save_to_json(self.settings, "settings.json")  # Save the default settings to settings.json

        detection_mode = self.settings["detection_mode"]
        if detection_mode == "threshold":
            self.detection_mode_instance = detection_modes.ThresholdBasedDetectionMode(self)
        elif detection_mode == "ai_model":
            selected_model = self.settings["ai_model"]
            predictors = self.app_metadata["ai_models"][selected_model]["predictors"]  # Get the predictors for the selected AI model
            model_path = self.app_metadata["ai_models"][selected_model]["path"]  # Get the model path for the selected AI model
            self.detection_mode_instance = detection_modes.AiModelDetectionMode(self, model_path, predictors)
        elif detection_mode == "fuzzy":
            self.detection_mode_instance = detection_modes.FuzzyMlDetectionMode()

        cameras: Dict[int, str] = video.list_available_cameras()
        self.stats_var_utility()
        self.root = tk.Tk()
        self.application_ui = ApplicationUI(
            self.root,
            stats_var_list=self.stats_var_for_UI,
            abbreviations=self.app_metadata["abbreviations"],
        )
        self.application_ui.status_bar_detection_mode.set(f"Detection Mode: {detection_mode.replace('_', ' ').title()}")
        self.application_ui.set_streaming_func_for_detection(self.start_video_streaming, self.stop_video_streaming)
        self.application_ui.set_settings_widow_params(self.settings.copy(), self.app_metadata)
        self.application_ui.set_stop_alarm_sound_function(self.alarm.stop_sound)
        self.application_ui.open_camera_selection_window(cameras)  # Open camera selection window on startup

    def stats_var_utility(self):
        self.stats_var = [
            "left_ear",
            "right_ear",
            "avg_ear",
            "eye_distance",
            "eye_distance_ratio",
            "left_eye_area",
            "left_eye_area_ratio",
            "right_eye_area",
            "right_eye_area_ratio",
            "face_bbox_area",
            "face_bbox_ratio",
            "face_rotation_angle",
            "drowsy_counter",
            "eye_status",
            "driver_state",
            "session_time",
        ]
        self.stats_var_for_UI = [
            "EAR Left",
            "EAR Right",
            "EAR Avg",
            "Eye Distance",
            "Eye Distance Ratio",
            "Eye Area Left",
            "Eye Area Left Ratio",
            "Eye Area Right",
            "Eye Area Right Ratio",
            "Face BBox Area",
            "Face BBox Ratio",
            "Face Rotation Angle",
            "Drowsy Counter",
            "Eye Status",
            "Driver State",
            "Session Time",
        ]

    def start_video_streaming(self):
        # Starting the video capture
        self.camera = cv.VideoCapture(self.application_ui.camera_identifier)
        if not self.camera.isOpened():  # Check if the camera is opened successfully
            print(f"Failed to open camera: {self.application_ui.camera_name}")
            print(f"Camera Identifier: {self.application_ui.camera_identifier}")
            self.application_ui.camera_feed_label.config(text=f"Error: Failed to open camera - {self.application_ui.camera_name}.")
            return

        # Start the frame synchronization
        self.sync_frame()

    def stop_video_streaming(self):
        """
        Stop the video streaming and release the camera resources.
        Also stop the frame recapture interval. So, all the resources related to the camera will be released.
        Change application state to normal and reset all stats to N/A.

        :return: None
        """
        if self.camera:
            self.camera.release()  # Release the camera
            self.camera = None

        # Stop the frame recapture interval if it is running
        # It was created using self.root.after() method
        # We can cancel it using self.root.after_cancel() method
        # It requires the ID of after() method.
        if self.frame_recapture_after_interval_id:
            self.root.after_cancel(self.frame_recapture_after_interval_id)
            self.frame_recapture_after_interval_id = None  # Reset the interval ID

    def sync_frame(self):
        """
        Synchronize the frame capture and processing.
        It handles and control the camera feed, detects facial landmarks, calculates EAR (Eye Aspect Ratio),
        and updates the GUI with the detected information.
        It also detect ts the drowsiness state of the driver based on the EAR values and take actions.

        It is VVI method that is called repeatedly to update the camera feed and process the frames.
        It is responsible for integrating lot of components together to make the application work.

        """
        status, frame = self.camera.read()  # Read a frame to ensure the camera is working
        if not status:
            self.application_ui.camera_feed_label.config(text=f"Error: Failed to read frame from camera.")
            return

        # Flip the frame horizontally for a mirror effect
        # This is useful for webcam applications where you want to see yourself as in a mirror.
        # If we don't flip, the left and right will be reversed.
        frame = cv.flip(frame, 1)

        # OpenCV return Numpy array and in BGR format, we need to convert it to RGB format
        frame_rgb = cv.cvtColor(frame, cv.COLOR_BGR2RGB)

        # ------------------ FACE DETECTION AND DROWSINESS DETECTION ------------------
        all_features: None | Dict = self.feature_extractor.extract_all_possible_features(frame_rgb)
        if all_features:
            # Drawing landmarks on the frame for visualization
            frame_rgb = self.face_detector.draw_landmarks(
                frame_rgb, all_features["left_eye_landmarks_px"], all_features["right_eye_landmarks_px"]
            )

            features = all_features["features"]
            result_dict = self.detection_mode_instance.detect_eye_state(features)
            if result_dict["is_drowsy"]:
                self.handle_drowsiness()
            else:
                self.handle_awake_state()
            stats_data_dict = self.generate_stats_dat_dict(features, result_dict)  # Generate the stats data dictionary
            self.application_ui.update_stats(stats_data_dict)  # Update the stats in the UI

        # ------------------- DISPLAYING FRAME ----------------------
        # Convert the frame to a PIL Image and display it
        image = Image.fromarray(frame_rgb)
        # (self.application_ui.camera_feed_label.winfo_width() * 0.8, self.application_ui.camera_feed_label.winfo_height() * 0.8)
        # width = self.application_ui.center_frame.winfo_width() * 0.98  # Get the width of the center frame
        # height = self.application_ui.center_frame.winfo_height() * 0.88  # Get the height of the center frame

        image.thumbnail((800, 600))  # Resize the image to fit within the label even if image is much larger.
        # image.resize((int(width), int(height)))
        # Above step is vvi because size of image vary due to different camera resolutions of different camera sources.
        self.image_for_tkinter = ImageTk.PhotoImage(image)  # ImageTk converts the PIL Image to a format that Tkinter can use
        # self is required for image_for_tkinter to persist, otherwise it will be destroyed by garbage collection

        self.application_ui.camera_feed_label.config(image=self.image_for_tkinter)  # Update the image label with the new frame

        # Schedule the next frame capture after 2(default) milliseconds
        self.frame_recapture_after_interval_id = self.root.after(self.frame_capture_interval, self.sync_frame)

    def handle_drowsiness(self, allowed_duration: int = 2) -> None:
        """
        Handle the drowsiness state.
        If the driver is drowsy, we will start a timer to check for prolonged drowsiness.

        :param allowed_duration:
            The duration in seconds for which the driver can be drowsy before taking action.
            If the driver is drowsy for more than this duration, we will take action.
            This is useful to avoid false positives(normal eye movement) and to ensure that we only take action when the driver is actually drowsy.
            Default is 2 seconds.
        :return: None

        :info:
            * We have two ways to handle drowsiness:
                * Time Based - If the driver is drowsy for more than 3 seconds, we will take action.
                * Frame Based - If the driver is drowsy for more than n frames(say 50), we will take action.
            * We will use the time based approach for now.
                * Time Based approach is more reliable as it takes into account the time the driver is drowsy.
        """
        # if first time drowsiness is detected, we will start the timer
        # Make sure to reset the timer if the driver is not drowsy
        if not self.is_drowsy:
            # Setting the drowsiness state to True and starting the timer
            self.is_drowsy = True
            self.drowsiness_start_time = time()  # Start the timer when the driver is first detected as drowsy
            return

        current_time = time()  # Get the current time
        time_diff = current_time - self.drowsiness_start_time  # Calculate the time difference (in sec)
        if time_diff > allowed_duration:
            # action to take when the driver is drowsy for more than allowed duration
            self.alarm.play_sound(0.5)  # Play the alarm sound for 0.5 seconds
            # Note that, play_sound function will call for every frame but if sound is already playing it will do nothing and return.

            # We will increase volume after every 2 seconds
            # This function will call for each frame
            # And frame capture interval is 2ms (stored in self.frame_capture_interval)
            # 1s = 1000ms, so 2s = 2000ms
            # So, 2000ms we want to increase the volume by 0.1
            # So, in 1ms we will increase the volume by 0.1/2000 = 0.00005
            # so, in 2ms we will increase the volume by 0.0001
            volume_increment_per_frame = (0.1 / 2000) * self.frame_capture_interval
            self.alarm.increase_volume(volume_increment_per_frame)  # Increase the volume of the alarm sound

            # Showing stop stop alarm sound button in the UI if user has disabled auto stop feature in settings.json
            if not self.settings["alarm"]["auto_stop_if_awake"]:
                self.application_ui.show_stop_alarm_button()  # Show the stop alarm sound button in the UI

    def handle_awake_state(self) -> None:
        """
        Handle the awake state of the driver.
        Mainly used to reset the drowsiness state and related variables when the driver is awake again.

        :return: None
        """
        # if driver is awake, reset the drowsiness state
        self.drowsiness_start_time = None
        self.is_drowsy = False  # Reset the drowsiness flag

        # We will stop the alarm sound only if user has enabled the auto stop feature in settings.json
        # If user has not enabled the auto stop feature, we will not stop the alarm sound and user has to stop it manually.
        if self.settings["alarm"]["auto_stop_if_awake"]:
            self.alarm.stop_sound()  # Stop the alarm sound if it is playing

    def generate_stats_dat_dict(self, features: Dict[str, Any], result_dict: Dict[str, Any]) -> Dict[str, str]:
        features["eye_status"] = result_dict["eye_status"]
        features["driver_state"] = result_dict["driver_state"]

        stats_data_dict = {}
        for index, ui_stat_var in enumerate(self.stats_var_for_UI):
            # Get the corresponding variable name from the stats_var list
            var_name = self.stats_var[index]
            if var_name in features:
                # If the variable is in features, use its value
                if type(features[var_name]) == float:
                    stats_data_dict[ui_stat_var] = f"{features[var_name]:.2f}"
                else:
                    stats_data_dict[ui_stat_var] = str(features[var_name])
            else:
                # If the variable is not found, set it to "N/A"
                stats_data_dict[ui_stat_var] = "N/A"
        return stats_data_dict


def main():
    app = App()
    tools.config_logging()  # Configure logging settings
    logging.info("Application started.")
    app.application_ui.start_detection()  # Start the video stream after initializing the app
    app.root.mainloop()  # Start the main event loop of the application


if __name__ == "__main__":
    main()  # Execute the main function of the application
    logging.info("Application finished.")
    logging.info("Exiting the application...")
    logging.info("------------------------------<<>>>------------------------------")
