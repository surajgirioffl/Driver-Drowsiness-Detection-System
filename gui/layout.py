"""
@file: gui/layout.py
@author: Suraj Kumar Giri
@description: This module defines the layout and UI components for the Driver Drowsiness Detection System application.
@init-date: 06th July 2025
@last-modified: 09th July 2025
"""

import os
from typing import List, Dict
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkinter import StringVar, BooleanVar
from utils import tools


# ---------------------- MAIN APPLICATION -------------------------
class ApplicationUI:
    """
    This class represents the main application UI.
    It creates the main window, menu bar, and the main layout.
    """

    @staticmethod
    def center_window(window, window_width=300, window_height=300):
        # Calculate screen width and height
        screen_width = window.winfo_screenwidth()  # Get the width of the screen
        screen_height = window.winfo_screenheight()  # Get the height of the screen

        # Calculate x and y coordinates for the window
        # We are calculating the top-left corner of the window to center it on the screen
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        # means if we start drawing the window from this (x, y) position then it will be centered on the screen.

        # Set the geometry of the window
        # geometry format: ""widthxheight+x_offset+y_offset""
        # if offset is not passed then it will be set to 0 by default and leads to top-left corner of the screen.
        window.geometry(f"{window_width}x{window_height}+{x}+{y}")

    def __init__(
        self,
        root: tk.Tk,
        title="Driver Drowsiness Detection System",
        size=(1150, 700),
        resizable=(True, True),
        stats_var_list: List[str] = None,
        abbreviations: Dict[str, str] = None,
    ) -> None:
        """
        Initializes the main application UI with the given parameters.
        :param root: The root Tkinter window.
        :param title: The title of the application window. Default is "Driver Drowsiness Detection System".
        :param size: The size of the application window as a tuple (width, height). Default is (1000, 700).
        :param resizable: A tuple indicating whether the window is resizable in width and height. Default is (True, True).
        :param stats_var_list: A list of statistics variable names to be displayed in the UI. Default is None.
                                * This is compulsory parameter, if not provided then may lead to errors or exceptions like ZeroDivisionError etc.
                                * Maximum 40 stats variables are allowed, if more than that then UI will not be able to display them properly.
                                * Try to pass even number of stats variables, if odd number of stats variables are passed then the last one will be displayed in the right sidebar only and may leads to little distorted grid layout.
                                * Try to minimize the name of the stats variables.
                                * Create a map in caller function to map the abbreviated stats variable names to their full names and pass it in `abbreviations` parameter.
                                * Also, create a map with abbreviated names as keys and their respected value as values. So, that you can update the stats variables later in the code.
        :param abbreviations: A dictionary of abbreviations to be displayed in the UI. Default is None.

        :return: None
        """
        self.root = root
        self.root.title(title)
        # self.root.geometry(f"{size[0]}x{size[1]}")
        self.center_window(self.root, size[0], size[1])  # Center the window on the screen
        self.root.resizable(*resizable)

        self.title = title
        self.stats_var_list = stats_var_list if stats_var_list else []
        self.abbreviations = abbreviations if abbreviations else {}
        self.stats_variables = {}  # Dictionary to store StringVars object to update stats later
        self.is_video_streaming = False  # Flag to indicate if video streaming is active

        # Setup the whole layout
        self.create_menu()
        self.create_layout()

    # ---------------------- MENUBAR --------------------------
    def create_menu(self):
        """Create the menu bar for the application."""
        menu_bar = tk.Menu(self.root)

        # File Menu
        file_menu = tk.Menu(menu_bar, tearoff=0)
        file_menu.add_command(label="Open File", command=self.open_file)
        file_menu.add_command(label="Exit", command=self.root.quit)
        menu_bar.add_cascade(label="File", menu=file_menu)

        # Settings Menu
        settings_menu = tk.Menu(menu_bar, tearoff=0)  # tearoff=0 means no line separating the menu from the main window
        settings_menu.add_command(label="Preferences", command=self.open_settings)
        menu_bar.add_cascade(label="Settings", menu=settings_menu)  # Adding Settings menu to the menu bar

        # Abbreviations Menu
        menu_bar.add_command(label="Abbreviations", command=self.show_abbreviations)

        # About Menu
        menu_bar.add_command(label="About", command=self.show_about)

        # Help Menu
        help_menu = tk.Menu(menu_bar, tearoff=0)
        help_menu.add_command(label="Contact", command=self.show_contact)
        menu_bar.add_cascade(label="Help", menu=help_menu)

        self.root.config(menu=menu_bar)

    # ---------------------- MAIN LAYOUT --------------------------
    def create_layout(self):
        """Create the main layout of the application."""
        # TOP BAR
        self.header_frame = tk.Frame(self.root, bg="lightblue", height=50)
        self.header_frame.pack(side="top", fill="x")
        tk.Label(self.header_frame, text=self.title, font=("Arial", 25, "bold"), bg="lightblue").pack(pady=10)

        # BOTTOM STATUS BAR
        self.status_bar_app_status = StringVar(value="Status: Ready")
        self.status_bar_detection_mode = StringVar(value="Detection Mode: Threshold Based")
        self.status_bar_frame = tk.Frame(self.root, bg="#272829", height=25)
        self.status_bar_frame.pack(side="bottom", fill="x")  # fill="x" makes it fill the horizontal space
        # anchor="w" aligns text to the left, "e" for right
        tk.Label(
            self.status_bar_frame,
            textvariable=self.status_bar_app_status,
            anchor="w",
            bg="#272829",
            fg="#97DEFF",
            font=("Arial", 12, "bold"),
        ).pack(side="left")
        tk.Label(
            self.status_bar_frame,
            textvariable=self.status_bar_detection_mode,
            anchor="e",
            bg="#272829",
            fg="#97DEFF",
            font=("Arial", 12, "bold"),
        ).pack(side="right")

        # -------------------------------------First Half of the window-------------------------------------
        # TOP FRAME (contains left, center, right) - First Half of the window
        self.top_frame = tk.Frame(self.root, height=500)  # Top area height
        self.top_frame.pack(side="top", fill="x")  # Place at the top, fill horizontally

        # LEFT SIDEBAR
        self.left_frame = tk.Frame(self.top_frame, bg="lightgrey", width=300, height=500)
        self.left_frame.pack(side="left", fill="y")  # fill="y" makes it fill the vertical space
        mid = len(self.stats_var_list) // 2
        self._setup_side_frame_layout(self.left_frame, self.stats_var_list[:mid], 500)

        # RIGHT SIDEBAR
        self.right_frame = tk.Frame(self.top_frame, bg="lightgrey", width=300, height=500)
        self.right_frame.pack(side="right", fill="y")
        self._setup_side_frame_layout(self.right_frame, self.stats_var_list[mid:], 500)

        # CENTER AREA (could be a placeholder for graphs or video feed)
        self.center_frame = tk.Frame(self.top_frame, bg="white", height=500)
        self.center_frame.pack(expand=True, fill="both")  # fill="both" makes it fill the remaining space
        self.center_frame.pack_propagate(False)  # prevent the frame from resizing to fit its contents
        self.camera_name_label = tk.Label(self.center_frame, text="Camera Feed", font=("Arial", 18, "bold"), bg="lightgrey")
        self.camera_name_label.pack(pady=5)
        self.camera_feed_label = tk.Label(self.center_frame, text="Camera Feed Placeholder", bg="white")  # To display image or video feed
        self.camera_feed_label.pack(expand=True, fill="both", padx=10, pady=5)

        # ----------------------- 2nd and last Half of the window---------------------
        # BOTTOM FRAME (contains buttons) - Second Half of the window
        self.bottom_frame = tk.Frame(self.root, height=300)  # Bottom area height
        self.bottom_frame.pack(side="bottom", fill="x")  # Place at the bottom, fill horizontally
        button_special_frame = tk.Frame(self.bottom_frame)  # to center the buttons
        button_special_frame.pack(pady=20)
        tk.Button(
            button_special_frame,
            text="Start Detection",
            bg="#ADB36E",
            padx=20,
            pady=8,
            font=("Arial", 14, "bold"),
            command=self.start_detection,
        ).pack(side="left", padx=20, pady=20)
        tk.Button(
            button_special_frame,
            text="Stop Detection",
            bg="#E798AE",
            padx=20,
            pady=8,
            font=("Arial", 14, "bold"),
            command=self.stop_detection,
        ).pack(side="left", padx=20, pady=20)

        self.stop_alarm_button = tk.Button(
            button_special_frame,
            text="Stop Alarm Sound ⏰",
            bg="#FF6F61",
            padx=20,
            pady=8,
            font=("Arial", 14, "bold"),
            command=self.stop_alarm_sound,
        )

    def _setup_side_frame_layout(
        self, parent_frame: tk.Frame, stat_var_list: List[str], parent_frame_height: int, font_size: int = 12
    ) -> None:
        """
        Setup the layout for a side frame containing statistics variables.
        :param parent_frame: The parent frame where the statistics variables will be displayed.
                                * parent frame may be left or right frame of the first half of the window to display stats variables.
        :param stat_var_list: A list of statistics variable names to be displayed in the frame.
                                * It should not complete list. Instead pass only half of the list because this function will setup the layout for one side frame only at a time.
        :param parent_frame_height: The height of the parent frame where the statistics variables will be displayed.
        :param font_size: The font size for the labels. Default is 12.
        :info: It dynamically calculates the padding(pady) for the labels based on the height of the parent frame and the number of statistics variables.
                * This ensures that the labels are evenly distributed within the frame.
        :return: None
        """
        # height of a single row in a grid depends upon - font size and padding(y)
        # We have to find pady to evenly distribute the stats var in both left and right frames
        # height of a single row = 2*pady + height of text
        # height of text = font_size * 1.5 (approximation, can vary with font)
        # height of all rows i.e total frame contents = len(stat_var_list) * height of a single row
        # parent_frame_height = len(stat_var_list) * (2*pady + height of text)
        # Using above formula to find pady
        pady = ((parent_frame_height / len(stat_var_list)) - (font_size * 2.5)) / 2
        print("Actual PadY Value", pady)
        if pady > 5:
            pady = 5  # Limit the padding to a maximum of 20 pixels
        if pady <= -1:
            # It will throw error if padding is negative
            # _tkinter.TclError: bad pad value "-1.xxxx": must be positive screen distanc
            pady = 0
        print("Updated PadY Value", pady)

        for i, stat_var_name in enumerate(stat_var_list):
            stat_var_label = tk.Label(parent_frame, text=f"{stat_var_name}:", width=18, font=("Arial", font_size), bg="lightgrey")
            stat_var_label.grid(row=i, column=0, padx=5, pady=pady)

            var_object = StringVar(value="--")  # Placeholder for actual data
            value_label = tk.Label(parent_frame, textvariable=var_object, font=("Helvetica", font_size, "bold"), fg="green", width=10)
            value_label.grid(row=i, column=1, padx=5, pady=pady)
            self.stats_variables[stat_var_name] = var_object  # Store the StringVar for later updates

    def update_stats(self, stats_data_dict: Dict[str, str]) -> None:
        """
        Update the statistics variables with the provided data.
        :param stats_data_dict: A dictionary containing statistics variable names as keys and their values as values.
                                * It should match the keys of self.stats_variables
        :return: None
        """
        for stat_var, value in stats_data_dict.items():
            self.stats_variables[stat_var].set(value)

    # ---------------------- Sample FUNCTIONS (Update these as per need) ---------------------
    def start_detection(self):
        """
        Start the video streaming and detection process.
        Note that: Before calling this function, must call set_streaming_func_for_detection().
        :return: None
        """
        if self.is_video_streaming:
            messagebox.showwarning("Detection", "Detection process is already running.")
            return

        self.start_video_streaming_function()  # Call the function to start video streaming (camera feed)
        self.status_bar_app_status.set("Detection Started ✅")
        self.is_video_streaming = True  # Flag to indicate that video streaming has started
        messagebox.showinfo("Detection", "Detection process started.")

    def stop_detection(self):
        """
        Stop the video streaming and detection process.
        Note that: Before calling this function, must call set_streaming_func_for_detection().
        :return: None
        """
        if self.is_video_streaming == False:
            messagebox.showwarning("Detection", "Detection process is not running.")
            return

        self.stop_video_streaming_function()  # Call the function to stop video streaming
        self.status_bar_app_status.set("Detection Stopped ⛔")
        self.is_video_streaming = False  # Flag to indicate that video streaming has stopped
        messagebox.showwarning("Detection", "Detection process stopped.")

    def set_streaming_func_for_detection(self, start_video_streaming_function, stop_video_streaming_function):
        """
        Set the functions to start and stop video streaming for detection.
        """
        self.start_video_streaming_function = start_video_streaming_function
        self.stop_video_streaming_function = stop_video_streaming_function

    def open_file(self):
        file_path = filedialog.askopenfilename(title="Select a File")
        if file_path:
            messagebox.showinfo("Selected File", f"You selected:\n{file_path}")
            self.status_var.set(f"Opened file: {file_path.split('/')[-1]}")

    def show_abbreviations(self):
        """Display a message box with the abbreviations used in the application."""
        message = ""
        for key, value in self.abbreviations.items():
            message += f"{key}: {value}\n"
        messagebox.showinfo(title="Abbreviations", message=message)

    def show_about(self):
        """Display an about message box with application details."""
        messagebox.showinfo("About", f"{self.title}\nDeveloped by: Suraj Kumar Giri\nGuided by: Dr. Prof. Anoop Kumar Tiwari\nVersion: 1.0")

    def show_contact(self):
        """Display a contact message box with developer's contact information."""
        messagebox.showinfo(title="Contact", message="\nName: Suraj Kumar Giri\nEmail: surajkumargiri2002@gmail.com\nPhone: +91 xxxxxxxxxx")

    # ---------------------- Camera Selection Window ---------------------
    def open_camera_selection_window(self, cameras: Dict[int, str]):
        self.camera_selection_window = tk.Toplevel(self.root)  # Toplevel creates a new window independent of the main window
        self.camera_selection_window.transient(self.root)  # Keep this window always above root
        self.camera_selection_window.grab_set()  # Prevent interaction with other windows (user must interact with it before returning to the main window)
        self.camera_selection_window.title("Select Camera")
        # self.camera_selection_window.geometry("400x300")
        ApplicationUI.center_window(self.camera_selection_window, 400, 300)  # Center the window on the screen

        cameras_values_for_dropdown: List = [f"{index}: {name}" for index, name in cameras.items()]
        cameras_values_for_dropdown.append("IP Camera")
        self.available_cameras = cameras  # Store the available cameras

        # Dropdown for camera selection
        self.dropdown = ttk.Combobox(
            self.camera_selection_window,
            values=cameras_values_for_dropdown,
            justify="center",
            state="readonly",
            font=("Arial", 15, "bold"),
        )
        self.dropdown.bind("<<ComboboxSelected>>", self.camera_dropdown_changed)
        self.dropdown.set("Select Camera")
        self.dropdown.pack(pady=10)

        #  # IP camera entry label and field
        self.ip_entry_label = tk.Label(self.camera_selection_window, text="Enter IP Camera URL", font=("Arial", 14, "bold"))
        self.ip_entry = tk.Entry(self.camera_selection_window, font=("Arial", 15, "bold"))
        # self.ip_entry.pack_forget()  # Hide the entry field initially

        # Button to start the application
        self.start_button = tk.Button(self.camera_selection_window, text="Start", font=("Arial", 15, "bold"), command=self.camera_selected)
        self.start_button.pack(pady=20)

        # Must call wait_window after creating all widgets in the camera selection window
        # This will block the main window until this window is closed
        self.root.wait_window(self.camera_selection_window)  # Wait until this window is closed

    def camera_dropdown_changed(self, event=None):
        """
        Handle the camera dropdown selection change.
        Show the IP entry field if "IP Camera" is selected.
        """
        camera = self.dropdown.get()
        if camera == "IP Camera":
            self.start_button.pack_forget()  # Hide the start
            self.ip_entry_label.pack(pady=10)
            self.ip_entry.pack(pady=5)  # Show the entry field for IP camera
            self.start_button.pack(pady=20)  # Show the start button again. So, it will appear always at the bottom of the window.
        else:
            self.ip_entry_label.pack_forget()
            self.ip_entry.pack_forget()  # Hide the entry field for other cameras

    def camera_selected(self):
        """
        Handle the start button click.
        Start the video capture based on the selected camera.
        """
        camera = self.dropdown.get()
        if camera == "IP Camera":
            camera = self.ip_entry.get()
        else:
            camera = camera.split(":")[0]  # Extract the camera index

        if camera.isdigit():
            self.camera_identifier = int(camera)  # Store camera index
            self.camera_name = self.available_cameras[self.camera_identifier]  # Get the camera name from the list
        else:
            # in case of IP camera, we directly use the URL
            self.camera_identifier = camera  # Store the url
            self.camera_name = "IP Camera"  # Set a default name for IP camera

        self.camera_selection_window.destroy()  # Close the camera selection window
        self.camera_name_label.config(text=f"Camera: {self.camera_name}")  # Update the camera name label

    # ---------------------- SETTINGS WINDOW ---------------------
    def open_settings(self):
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Settings")
        self.center_window(settings_window, 600, 650)

        # ========== Detection Settings ==========
        frame1 = tk.LabelFrame(settings_window, text="Detection", padx=10, pady=10)
        frame1.pack(fill="x", padx=10, pady=5)

        # Detection mode
        tk.Label(frame1, text="Detection Mode:").grid(row=0, column=0, sticky="w")
        detection_mode = ttk.Combobox(frame1, state="readonly", values=self.app_metadata["detection_modes"])
        detection_mode.set(self.settings["detection_mode"])
        detection_mode.grid(row=0, column=1, sticky="w")

        # Threshold
        tk.Label(frame1, text="Threshold:").grid(row=1, column=0, sticky="w")
        threshold = tk.Entry(frame1)
        threshold.insert(0, str(self.settings["threshold"]))  # Default value or user's value
        threshold.grid(row=1, column=1, sticky="w")

        # AI Model
        tk.Label(frame1, text="AI Model:").grid(row=2, column=0, sticky="w")
        ai_model = ttk.Combobox(frame1, state="readonly", values=list(self.app_metadata["ai_models"].keys()))
        ai_model.set(self.settings["ai_model"])  # Default value or user's value
        ai_model.grid(row=2, column=1, sticky="w")

        # Allowed duration
        tk.Label(frame1, text="Allowed Drowsiness Duration (s):").grid(row=3, column=0, sticky="w")
        allowed_dur = tk.Entry(frame1)
        allowed_dur.insert(0, str(self.settings["allowed_drowsiness_duration"]))
        allowed_dur.grid(row=3, column=1, sticky="w")

        # ========== Alarm Settings ==========
        frame2 = tk.LabelFrame(settings_window, text="Alarm", padx=10, pady=10)
        frame2.pack(fill="x", padx=10, pady=5)

        # Alarm enabled
        alarm_enabled = tk.BooleanVar(value=self.settings["alarm"]["enabled"])
        tk.Checkbutton(frame2, text="Enabled", variable=alarm_enabled).grid(row=0, column=0, sticky="w")

        # Initial Volume
        tk.Label(frame2, text="Initial Volume:").grid(row=1, column=0, sticky="w")
        initial_volume = tk.Entry(frame2)
        initial_volume.insert(0, str(self.settings["alarm"]["initial_volume"]))
        initial_volume.grid(row=1, column=1, sticky="w")

        # Volume increment
        tk.Label(frame2, text="Volume Increment/sec:").grid(row=2, column=0, sticky="w")
        vol_inc = tk.Entry(frame2)
        vol_inc.insert(0, str(self.settings["alarm"]["volume_increment_per_second"]))
        vol_inc.grid(row=2, column=1, sticky="w")

        # Loop
        loop = tk.BooleanVar(value=self.settings["alarm"]["loop"])
        tk.Checkbutton(frame2, text="Loop Alarm", variable=loop).grid(row=3, column=0, sticky="w")

        # Auto stop
        auto_stop = tk.BooleanVar(value=self.settings["alarm"]["auto_stop_if_awake"])
        tk.Checkbutton(frame2, text="Auto Stop if Awake", variable=auto_stop).grid(row=4, column=0, sticky="w")

        # ========== Logging Settings ==========
        frame3 = tk.LabelFrame(settings_window, text="Logging", padx=10, pady=10)
        frame3.pack(fill="x", padx=10, pady=5)

        tk.Label(frame3, text="Root Log Dir:").grid(row=0, column=0, sticky="w")
        root_log = tk.Entry(frame3)
        root_log.insert(0, self.settings["logging"]["root_log_dir"])
        root_log.grid(row=0, column=1, sticky="w")

        tk.Label(frame3, text="Filename:").grid(row=1, column=0, sticky="w")
        filename = tk.Entry(frame3)
        filename.insert(0, self.settings["logging"]["filename"])
        filename.grid(row=1, column=1, sticky="w")

        tk.Label(frame3, text="Image Log Dir:").grid(row=2, column=0, sticky="w")
        image_log = tk.Entry(frame3)
        image_log.insert(0, self.settings["logging"]["image_log_dir"])
        image_log.grid(row=2, column=1, sticky="w")

        # ========== Save Button ==========
        def save_settings():
            # Example: Save settings to self.settings (later you can save to file)
            self.settings["detection_mode"] = detection_mode.get()
            self.settings["threshold"] = float(threshold.get())
            self.settings["ai_model"] = ai_model.get()
            self.settings["allowed_drowsiness_duration"] = int(allowed_dur.get())

            self.settings["alarm"]["enabled"] = alarm_enabled.get()
            self.settings["alarm"]["initial_volume"] = float(initial_volume.get())
            self.settings["alarm"]["volume_increment_per_second"] = float(vol_inc.get())
            self.settings["alarm"]["loop"] = loop.get()
            self.settings["alarm"]["auto_stop_if_awake"] = auto_stop.get()

            self.settings["logging"]["root_log_dir"] = root_log.get()
            self.settings["logging"]["filename"] = filename.get()
            self.settings["logging"]["image_log_dir"] = image_log.get()

            print("Saved Settings:", self.settings)
            tools.save_to_json(self.settings, "settings.json")  # Save settings to a JSON file
            settings_window.destroy()  # Close window

        tk.Button(settings_window, text="Save", bg="green", font=("Arial", 12, "bold"), command=save_settings).pack(pady=10)
        tk.Button(
            settings_window,
            text="Reset To Default",
            bg="red",
            command=lambda: os.remove("settings.json") if os.path.exists("settings.json") else None,
        ).pack(pady=5)
        ttk.Separator(settings_window, orient="horizontal").pack(fill="x", pady=2)
        tk.Label(
            settings_window, text="Note: Changes will take effect after restarting the application.", font=("Arial", 12, "bold"), fg="red"
        ).pack(pady=20)

    def set_settings_widow_params(self, user_settings: Dict, app_metadata):
        """
        Set the parameters for the settings window.
        Must be called before opening the settings window.

        :param user_settings: A dictionary containing user settings.
        :param app_metadata: A dictionary containing application metadata.
        :return: None
        """
        self.settings = user_settings
        self.app_metadata = app_metadata

    # ---------------------- OTHERS ---------------------
    def show_stop_alarm_button(self):
        """
        Show the stop alarm button if it is not currently visible.
        """
        if self.stop_alarm_button.winfo_ismapped():  # winfo_ismapped() return True if the widget is currently visible else False
            return  # Button is already visible
        self.stop_alarm_button.pack(pady=10)

    def hide_stop_alarm_button(self):
        """
        Hide the stop alarm button if it is currently visible.
        """
        if self.stop_alarm_button.winfo_ismapped():
            self.stop_alarm_button.pack_forget()

    def stop_alarm_sound(self):
        """
        Stop the alarm sound.
        Note that: Before calling this function, must call set_stop_alarm_sound_function().
        :return: None
        """
        self.stop_alarm_sound_function()
        self.hide_stop_alarm_button()  # Will hide the stop alarm button after stopping the sound

    def set_stop_alarm_sound_function(self, stop_alarm_sound_function):
        """
        Set the function to stop the alarm sound.
        :param stop_alarm_sound_function: The function to stop the alarm sound.
        :return: None
        """
        self.stop_alarm_sound_function = stop_alarm_sound_function


# ---------------------- RUN APPLICATION -------------------------
if __name__ == "__main__":
    stats_var = [f"Test {i+1}" for i in range(40)]
    root = tk.Tk()
    app = ApplicationUI(root, stats_var_list=stats_var, abbreviations={"EAR": "Eye Aspect Ratio", "DMS": "Driver Monitoring System"})
    app.open_camera_selection_window()  # Open camera selection window on startup
    root.mainloop()
