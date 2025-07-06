"""
@file: gui.py
@author: Suraj Kumar Giri
@description: This module provides a Graphical User interface for the application.
@init-date: 29th June 2025 
@last-modified: 6th July 2025
@note: This is old GUI module of the application. Deprecated on 6th July 2025.
        * This module is not used anymore. The new GUI includes in the package `gui`.
        * The new GUI is more advanced and has more features than this old GUI.
        * This module is kept for reference and future use if needed.
@warning: This module is deprecated and will be removed in future versions.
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


class App:
    def __init__(self, size: str = "600x800") -> None:
        """
        Initialize the application.
        """
        # Create the main window
        self.root = tk.Tk()
        self.root.geometry(size)  # Set the window size
        # self.root.resizable(False, False)
        self.root.title("Driver Drowsiness Detection System")
        self.frame_capture_interval = 2  # Interval in milliseconds to capture frame (default is 2ms)
        self.face_detector = FaceDetector()  # Initialize the Face detector
        self.drowsiness_detector = DrowsinessDetector()  # Initialize the Drowsiness detector
        self.is_drowsy = False  # Flag to indicate if the driver is drowsy
        self.drowsiness_start_time = None  # Time when drowsiness started
        self.alarm = Alarm()  # Initialize the Alarm class for sound notifications

    def create_initial_widgets(self) -> None:
        cameras = video.list_available_cameras()
        self.camera_available = cameras
        cameras: List = [f"{index}: {name}" for index, name in cameras.items()]
        cameras.append("IP Camera (e.g. RTSP, HTTP)")

        # Dropdown for camera selection
        self.dropdown = ttk.Combobox(
            self.root,
            values=cameras,
            justify="center",
            state="readonly",
            font=("Arial", 18, "bold"),
        )
        self.dropdown.bind("<<ComboboxSelected>>", self.camera_dropdown_changed)
        self.dropdown.set("Select Camera")
        self.dropdown.pack(pady=10)

        # IP camera entry field if required
        self.ip_entry_label = tk.Label(self.root, text="Enter IP Camera URL", font=("Arial", 14, "bold"))
        self.ip_entry = tk.Entry(self.root, font=("Arial", 15, "bold"))
        # self.ip_entry.pack_forget()  # Hide the entry field initially

        # Button to start the application
        self.start_button = tk.Button(self.root, text="Start", font=("Arial", 18, "bold"), command=self.camera_selected)

    def camera_dropdown_changed(self, event=None):
        """
        Handle the camera dropdown selection change.
        Show the IP entry field if "IP Camera" is selected.
        """
        camera = self.dropdown.get()
        if camera == "IP Camera (e.g. RTSP, HTTP)":
            self.ip_entry_label.pack(pady=10)
            self.ip_entry.pack(pady=10)  # Show the entry field for IP camera
        self.start_button.pack(pady=10)  # Show the start button

    def camera_selected(self):
        """
        Handle the start button click.
        Start the video capture based on the selected camera.
        """
        # Removing previous selected camera label if exists
        if hasattr(self, "camera_label"):
            self.camera_label.destroy()

        camera = self.dropdown.get()
        if camera == "IP Camera (e.g. RTSP, HTTP)":
            camera = self.ip_entry.get()
        else:
            camera = camera.split(":")[0]  # Extract the camera index
        self.start_camera(camera)

    def __destroy_initial_widgets(self):
        """
        Destroy the initial widgets and create the camera label.
        """
        self.dropdown.destroy()
        self.ip_entry_label.destroy()
        self.ip_entry.destroy()
        self.start_button.destroy()

    def pack_stats_widgets(self):
        """
        Pack the widgets for displaying different stats like EAR, eye status, etc.
        This method can be used to display additional information about the camera feed.
        This will display different information after the camera feed starts.
        So, must call only after the camera feed starts.
        """
        self.stats_frame = tk.Frame(self.root, bg="white", bd=2, relief="groove")  # bd is border width, relief is the type of border
        self.stats_frame.pack(pady=10)

        # Row 0
        tk.Label(self.stats_frame, text="Left EAR:", width=15, font=("Arial", 12, "bold")).grid(row=0, column=0, sticky="w", padx=10)
        self.left_ear_label = tk.Label(self.stats_frame, text="--", font=("Arial", 12))
        self.left_ear_label.grid(row=0, column=1, sticky="w")

        # Row 1
        tk.Label(self.stats_frame, text="Right EAR:", width=15, font=("Arial", 12, "bold")).grid(row=1, column=0, sticky="w", padx=10)
        self.right_ear_label = tk.Label(self.stats_frame, text="--", font=("Arial", 12))
        self.right_ear_label.grid(row=1, column=1, sticky="w")

        # Row 2
        tk.Label(self.stats_frame, text="Average EAR:", width=15, font=("Arial", 12, "bold")).grid(row=2, column=0, sticky="w", padx=10)
        self.avg_ear_label = tk.Label(self.stats_frame, text="--", font=("Arial", 12))
        self.avg_ear_label.grid(row=2, column=1, sticky="w")

        # Row 3
        tk.Label(self.stats_frame, text="Eye Status:", width=15, font=("Arial", 12, "bold")).grid(row=3, column=0, sticky="w", padx=10)
        self.eye_status_label = tk.Label(self.stats_frame, text="--", font=("Arial", 12), fg="green")
        self.eye_status_label.grid(row=3, column=1, sticky="w")

        # Row 4
        tk.Label(self.stats_frame, text="Driver State:", width=15, font=("Arial", 12, "bold")).grid(row=4, column=0, sticky="w", padx=10)
        self.person_state_label = tk.Label(self.stats_frame, text="--", font=("Arial", 12), fg="green")
        self.person_state_label.grid(row=4, column=1, sticky="w")

    def start_camera(self, camera_value: str | int = 0):
        """
        Start the video capture.
        """
        if camera_value.isdigit():
            camera_value = int(camera_value)
            camera_name = self.camera_available[camera_value]
        else:
            # in case of IP camera, we directly use the URL
            camera_name = camera_value

        self.__destroy_initial_widgets()

        # Starting the video capture
        self.camera_label = tk.Label(self.root, text=f"Camera: {camera_name}", font=("Arial", 18, "bold", "underline"))
        self.camera_label.pack(pady=20)

        self.camera = cv.VideoCapture(camera_value)
        if not self.camera.isOpened():  # Check if the camera is opened successfully
            self.camera_label.config(text=f"Error: Failed to open camera - {camera_name}.")
            return

        # Create a label to display the camera feed
        self.image_label = tk.Label(self.root)
        self.image_label.pack(pady=10)

        # Create a placeholder to display eye statistics
        self.pack_stats_widgets()  # Pack the stats widgets to display eye statistics

        # Start the frame synchronization
        self.sync_frame()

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

    def handle_awake_state(self) -> None:
        """
        Handle the awake state of the driver.
        Mainly used to reset the drowsiness state and related variables when the driver is awake again.

        :return: None
        """
        # if driver is awake, reset the drowsiness state
        self.drowsiness_start_time = None
        self.is_drowsy = False  # Reset the drowsiness flag
        self.alarm.stop_sound()  # Stop the alarm sound if it is playing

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
            self.camera_label.config(text=f"Error: Failed to read frame from camera.")
            return

        # Flip the frame horizontally for a mirror effect
        # This is useful for webcam applications where you want to see yourself as in a mirror.
        # If we don't flip, the left and right will be reversed.
        frame = cv.flip(frame, 1)

        # OpenCV return Numpy array and in BGR format, we need to convert it to RGB format
        frame_rgb = cv.cvtColor(frame, cv.COLOR_BGR2RGB)

        # Detect facial landmarks in the frame for the first face detected
        res = self.face_detector.get_eye_landmarks(frame_rgb, frame_rgb.shape[1], frame_rgb.shape[0])
        if res:
            frame_rgb, left_eye_landmarks, right_eye_landmarks = res  # Extracting the landmarks from the result
            left_EAR = self.drowsiness_detector.calculate_eye_aspect_ratio(left_eye_landmarks)
            right_EAR = self.drowsiness_detector.calculate_eye_aspect_ratio(right_eye_landmarks)

            self.left_ear_label.config(text=f"{left_EAR:.2f}")
            self.right_ear_label.config(text=f"{right_EAR:.2f}")
            self.avg_ear_label.config(text=f"{(right_EAR+left_EAR)/2:.2f}")

            is_left_closed = self.drowsiness_detector.is_eye_closed(left_EAR)
            is_right_closed = self.drowsiness_detector.is_eye_closed(right_EAR)
            if is_left_closed and is_right_closed:
                # This is drowsiness state, both eyes are closed
                self.eye_status_label.config(text="Both Eyes Closed", fg="red")
                self.person_state_label.config(text="Drowsy", fg="red")
                self.handle_drowsiness()

            elif is_left_closed:
                self.eye_status_label.config(text="Left Eye Closed", fg="orange")
                self.person_state_label.config(text="Blink", fg="orange")
                self.handle_awake_state()  # Reset drowsiness state if only one eye is closed
            elif is_right_closed:
                self.eye_status_label.config(text="Right Eye Closed", fg="orange")
                self.person_state_label.config(text="Blink", fg="orange")
                self.handle_awake_state()  # Reset drowsiness state if only one eye is closed
            else:
                self.eye_status_label.config(text="Both Eyes Open", fg="green")
                self.person_state_label.config(text="Awake", fg="green")
                self.handle_awake_state()  # Reset drowsiness state if both eyes are open

        # Convert the frame to a PIL Image and display it
        image = Image.fromarray(frame_rgb)
        image.thumbnail((800, 600))  # Resize the image to fit within the label even if image is much larger.
        # Above step is vvi because size of image vary due to different camera resolutions of different camera sources.
        self.image_for_tkinter = ImageTk.PhotoImage(image)  # ImageTk converts the PIL Image to a format that Tkinter can use
        # self is required for image_for_tkinter to persist, otherwise it will be destroyed by garbage collection

        self.image_label.config(image=self.image_for_tkinter)  # Update the image label with the new frame

        self.root.after(self.frame_capture_interval, self.sync_frame)  # Schedule the next frame capture after 2(default) milliseconds


def main() -> None:
    app = App()
    app.create_initial_widgets()

    # Start the main event loop
    app.root.mainloop()


if __name__ == "__main__":
    main()
