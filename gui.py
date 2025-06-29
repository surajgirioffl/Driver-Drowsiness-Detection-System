"""
@file: gui.py
@author: Suraj Kumar Giri
@description: This module provides a Graphical User interface for the application.
@init-date: 29th June 2025 
@last-modified: 29th June 2025
"""

from typing import List
import tkinter as tk
from tkinter import ttk
from utils import video
import cv2 as cv


class App:
    def __init__(self, size: str = "600x800") -> None:
        """
        Initialize the application.
        """
        # Create the main window
        self.root = tk.Tk()
        self.root.geometry(size)  # Set the window size
        self.root.resizable(False, False)
        self.root.title("Driver Drowsiness Detection System")

    def create_intial_widgets(self) -> None:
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
        self.dropdown.pack()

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

    def destroy_initial_widgets(self):
        """
        Destroy the initial widgets and create the camera label.
        """
        self.dropdown.destroy()
        self.ip_entry_label.destroy()
        self.ip_entry.destroy()
        self.start_button.destroy()

    def start_camera(self, camera_value: str | int = 0):
        """
        Start the video capture.
        """
        if camera_value.isdigit():
            camera_value = int(camera_value)
            camera_name = self.camera_available[camera_value]
        else:
            camera_name = camera_value

        self.destroy_initial_widgets()

        # Starting the video capture
        self.camera_label = tk.Label(self.root, text=f"Camera: {camera_name}", font=("Arial", 18, "bold", "underline"))
        self.camera_label.pack(pady=10)


def main() -> None:
    app = App()
    app.create_intial_widgets()

    # Start the main event loop
    app.root.mainloop()


if __name__ == "__main__":
    main()
