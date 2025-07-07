"""
@file: detector.py
@author: Suraj Kumar Giri
@description: This module provides functions to detect drowsiness in a video stream.
@init-date: 30th June 2025
@last-modified: 04th July 2025
"""

from typing import List, Dict, Any, Tuple
from math import atan2, degrees
import mediapipe as mp
import mediapipe.python.solutions.face_mesh as mp_face_mesh
import mediapipe.python.solutions.drawing_utils as mp_drawing
import cv2 as cv
from PIL.Image import Image


class Tools:
    """Utility class for common mathematical calculations or others."""

    def __init__(self) -> None:
        pass

    @staticmethod
    def calculate_euclidean_distance(point1: tuple, point2: tuple) -> float:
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

    @staticmethod
    def calculate_polygon_area_using_shoelace(points: List[Tuple[int, int]]) -> float:
        """
        Calculate the area of a polygon using the Shoelace formula.
        See: https://en.wikipedia.org/wiki/Shoelace_formula
        See: https://chatgpt.com/s/t_6867908cf12c81918e183bab866b58d3
        This function calculates the area of a polygon given its vertices using the Shoelace theorem.
        Note that: the points should be in the order of the polygon vertices (either clockwise or counterclockwise).

        :param points: List of tuples containing the x and y coordinates of the polygon vertices.
        :return: The area of the polygon.
        """
        # Formula:
        # area = 0.5 x |Σ(x(i)*y(i+1) - x(i+1)*y(i))|
        # Summation will performed from i=0 to i=n-1, where n is the number of vertices.
        no_of_vertices = len(points)
        area = 0.0

        for i in range(no_of_vertices):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % no_of_vertices]
            # Wrap around to the first point after the last point (Last points meets the first point)
            area += (x1 * y2) - (x2 * y1)
        return abs(area) / 2.0  # Return the absolute value of the area divided by 2 to get the final area of the polygon


class FaceDetector:
    def __init__(self) -> None:
        # Initialize the MediaPipe FaceMesh class
        self.face_mesh = mp_face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1, refine_landmarks=True)

    def get_all_landmarks(self, image) -> List[Dict] | None:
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
    ) -> Tuple[Image, List[Tuple[int, int]], List[Tuple[int, int]]] | None:
        """
        Get eye landmarks from the input image.
        This function also draws the eye landmarks on the image for visualization.

        :param image: Input image in RGB format.
        :return: List of eye landmarks if detected, otherwise None.
        """
        landmarks = self.get_all_landmarks(image)  # Landmarks for the first face detected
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

    def get_eye_landmarks_without_drawing(
        self, landmarks: List[Dict], image_width: int, image_height: int
    ) -> Tuple[List[Tuple[int, int]], List[Tuple[int, int]]]:
        """
        Get eye landmarks from the given facial landmarks.
        This function does not draw the eye landmarks on the image.
        It is useful when you want to process the landmarks without modifying the original image.

        :param landmarks: List of facial landmarks. Return by get_all_landmarks() function. Must check if landmarks is not None before calling this function.
        :param image_width: Width of the image in pixels.
        :param image_height: Height of the image in pixels.

        :return: List of eye landmarks(in pixel format).
        """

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
            left_eye_landmarks_px.append((x, y))

        right_eye_landmarks_px = []
        for lm_dict in right_eye_landmarks:
            x, y = int(lm_dict.x * image_width), int(lm_dict.y * image_height)
            right_eye_landmarks_px.append((x, y))
        return left_eye_landmarks_px, right_eye_landmarks_px

    def draw_landmarks(
        self, image: Image, left_eye_landmarks_px: List[Tuple[int, int]], right_eye_landmarks_px: List[Tuple[int, int]]
    ) -> Image:
        """
        Draw the eye landmarks on the image.
        It is special function to draw the eye landmarks on the image.
        This function is used to visualize the eye landmarks on the image.

        :param image: Input image in RGB format.
        :param left_eye_landmarks_px: List of pixel coordinates of left eye landmarks.
        :param right_eye_landmarks_px: List of pixel coordinates of right eye landmarks.
        :return: Image with eye landmarks drawn on it.
        """
        for x, y in left_eye_landmarks_px + right_eye_landmarks_px:
            cv.circle(image, center=(x, y), radius=2, color=(0, 255, 0), thickness=2)
        return image

    def get_all_bbox_attributes(self, landmarks: List[Dict], image_width: int, image_height: int) -> dict[str, float]:
        """
        Get the bounding box attributes for the given landmarks.
        It will return all attributes of bounding box in pixel format.

        :param landmarks: List of landmarks. Return by get_all_landmarks() function.
        :return: Dictionary containing the bounding box attributes in pixel format.
        """

        # Sample format of landmarks (normalized coordinates - default in MediaPipe):
        # "landmark": [
        #     {"x": 0.5, "y": 0.5, "z": 0.0},  # Point 1
        #     {"x": 0.6, "y": 0.6, "z": 0.0},  # Point 2
        #     # ... more points ...
        x_coordinates = []
        y_coordinates = []
        for landmark in landmarks:
            x_coordinates.append(landmark.x * image_width)  # Convert normalized x to pixel x
            y_coordinates.append(landmark.y * image_height)  # Convert normalized y to pixel y
        x_min = min(x_coordinates)
        x_max = max(x_coordinates)
        y_min = min(y_coordinates)
        y_max = max(y_coordinates)
        width = x_max - x_min  # width of the bounding box
        height = y_max - y_min  # height of the bounding box
        area = width * height  # area of the bounding box

        res = {
            "x_min": x_min,
            "x_max": x_max,
            "y_min": y_min,
            "y_max": y_max,
            "width": width,
            "height": height,
            "area": area,
        }
        return res

    def get_face_bbox_ratio(self, bbox_area: float, image_width: int, image_height: int) -> float:
        """
        Get the ratio of the face wrt the image size.
        It gives the ratio of the bounding box attributes to the image size.
        It is used to determine the size of the face in the image.

        :param bbox_attributes: Dictionary containing the bounding box attributes.
        :param image_width: Width of the image in pixels.
        :param image_height: Height of the image in pixels.

        :return: The ratio of the face wrt the image size (float).
        """
        return bbox_area / (image_width * image_height)

    def get_center_of_eye(self, eye_coordinates_px: List[Tuple[int, int]]) -> Tuple[Tuple[float, float], Tuple[float, float]]:
        """
        Get the center coordinates of the given eye.
        It returns the center coordinates of the eye in pixel format like (2px, 3px)
        This function calculates the average of the x and y coordinates of the eye landmarks to determine the center of the eye.

        :param eye_coordinates_px: List of tuples containing pixel coordinates of eye landmarks. Use get_eye_landmarks_without_drawing() function to get the eye coordinates.
        :return: Tuple containing the center coordinates of the eye in pixel format.
        """
        x_coordinates = []
        y_coordinates = []
        for x, y in eye_coordinates_px:
            x_coordinates.append(x)
            y_coordinates.append(y)

        # Calculate the center of the eye by taking the average of the x and y coordinates
        center_x = sum(x_coordinates) / len(x_coordinates)
        center_y = sum(y_coordinates) / len(y_coordinates)
        return (center_x, center_y)

    def fetch_eye_distance(self, left_eye_center_coordinate: Tuple[int, int], right_eye_center_coordinate: Tuple[int, int]) -> float:
        """
        Fetch the distance between the center of left and right eye.
        Use get_center_of_eye() function to get the center coordinates of the eyes.

        :param left_eye_center_coordinate: Tuple containing the center coordinates of the left eye in pixel format.
        :param right_eye_center_coordinate: Tuple containing the center coordinates of the right eye in pixel format.
        :return: The distance between the center of left and right eye in pixel format.
        """
        return Tools.calculate_euclidean_distance(left_eye_center_coordinate, right_eye_center_coordinate)

    def get_eye_area(self, eye_coordinates_px: List[Tuple[int, int]]) -> float:
        """
        Calculate the area of the eye using the Shoelace formula.
        This function calculates the area of the eye polygon formed by the eye landmarks.
        Note that coordinate should be in pixel format like [(x1, y1), (x2, y2), ...] and order of points should be in clockwise or counterclockwise direction.

        :param eye_coordinates_px: List of tuples containing pixel coordinates of eye landmarks. Use get_eye_landmarks_without_drawing() function to get the eye coordinates.
        :return: The area of the eye in pixel format.
        """
        return Tools.calculate_polygon_area_using_shoelace(eye_coordinates_px)

    def calculate_face_rotation_angle(self, left_eye_center: Tuple[int, int], right_eye_center: Tuple[int, int]) -> float:
        """
        Calculate the rotation angle of the face based on the eye centers.
        if angle is 0, then face is looking straight, if angle is -ve, then face is looking left, if angle is +ve, then face is looking right.
        Clockwise rotation is positive and counter-clockwise rotation is negative.
        This is because we are subtracting right eye center from left eye center.

        :param left_eye_center: Tuple containing the center coordinates of the left eye in pixel format.
        :param right_eye_center: Tuple containing the center coordinates of the right eye in pixel format.
        :return: The rotation angle of the face in degrees.
        """
        x1, y1 = left_eye_center
        x2, y2 = right_eye_center
        dx = x2 - x1
        dy = y2 - y1

        angle_rad = atan2(dy, dx)
        return degrees(angle_rad)  # Convert radians to degrees


class DrowsinessDetector:
    def __init__(self) -> None:
        pass

    def __calculate_EAR(self, eye_landmarks: List[tuple]) -> float:
        """
        Calculate the Eye Aspect Ratio (EAR) for a single eye.
        EAR is used to determine if the eyes are closed or open.

        :param eye_landmarks: List of tuples containing pixel coordinates of eye landmarks.
        :return: The EAR for the eye.

        :info:
            * Eye Aspect Ratio (EAR) is formula to determine if the eye is closed or open.
            * When Eye is Open EAR is high.
            * When Eye is Closed EAR is low.
            * 6 points are used to calculate EAR for each eye.
                    p1 ---- p4  (horizontal)
                    |      |
                    p2      p6   (vertical)
                    |      |
                    p3 ---- p5  (vertical)
            * Again:
                    p1      p4      → Horizontal (corner to corner)
                    ●-------●

                    ●      ●       → Vertical (top-middle and bottom-middle)
                    p2     p6

                    ●      ●       → Vertical (top-inner and bottom-inner)
                    p3     p5
            * Here,
                * p1 represents pixel of landmark 33
                * p2 represents pixel of landmark 160
                * p3 represents pixel of landmark 158
                * p4 represents pixel of landmark 133
                * p5 represents pixel of landmark 153
                * p6 represents pixel of landmark 144.
            * When Eye is open:
                * Width stays same, height is high.
            * When Eye is closed:
                * Width remains same, height becomes near zero.
            * Height = average of two vertical distances (p2 to p6) and (p3 to p5)
                * height1 = distance between p2 and p6
                * height2 = distance between p3 and p5
            * Width = horizontal distance (p1 to p4)
            * Formula is:
                * EAR = (height1 + height2) / (2 * width)
                * Note that: (height1 + height2) is divided by 2 to get average height.
            * EAR is a ratio, so it is unitless.
            * Note that, each point is a coordinate in 2D plane. So, to find distance between two points, we will use Euclidean distance formula.

        """
        # We have
        # eye_landmarks = [p1, p2, p3, p4, p5, p6]
        p1, p2, p3, p4, p5, p6 = eye_landmarks
        height1 = Tools.calculate_euclidean_distance(p2, p6)  # Vertical distance between top-middle and bottom-middle
        height2 = Tools.calculate_euclidean_distance(p3, p5)  # Vertical distance between top-inner and bottom-inner
        width = Tools.calculate_euclidean_distance(p1, p4)  # Horizontal distance between corner to corner

        EAR = (height1 + height2) / (2.0 * width)  # Formula to calculate EAR
        return EAR

    def calculate_eye_aspect_ratio(self, eye_landmarks: List[tuple]) -> float:
        """
        Calculate the Eye Aspect Ratio (EAR) for an eye.
        Call it for both eyes separately.
        EAR is used to determine if the eyes are closed or open.

        :param eye_landmarks: List of tuples containing pixel coordinates of eye landmarks.
        :return: The EAR for the eye.
        """
        return self.__calculate_EAR(eye_landmarks)

    def is_eye_closed(self, eye_aspect_ratio: float, threshold: float = 0.2) -> bool:
        """
        Determine the eye status based on the EAR values.
        If the EAR is below the threshold, it indicates that the eye is closed.
        If both eyes are below the threshold, it indicates drowsiness. (Caller should call this function for both eyes separately.)

        :param eye_aspect_ratio: The EAR value for the eye.
        :param threshold: The threshold value to determine if the eye is closed.
        :return: True if the eye is closed, False otherwise.
        """
        return eye_aspect_ratio < threshold  # If EAR is less than threshold, eye is closed


if __name__ == "__main__":
    # Example usage of the Detector class
    detector = FaceDetector()
    print("Detector initialized successfully.")
