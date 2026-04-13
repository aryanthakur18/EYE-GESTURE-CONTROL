"""
Eye Tracker Module
Handles eye landmark detection using MediaPipe Face Mesh
"""

import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import numpy as np


class EyeTracker:
    """
    Tracks eye landmarks and calculates eye metrics using MediaPipe Face Mesh
    """
    
    def __init__(self):
        """Initialize MediaPipe Face Landmarker with optimized settings for real-time performance"""
        # Path to the model file
        import os
        model_path = os.path.join(os.path.dirname(__file__), 'face_landmarker.task')
        
        # Create FaceLandmarker
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.FaceLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            num_faces=1,
            min_face_detection_confidence=0.5,
            min_face_presence_confidence=0.5,
            min_tracking_confidence=0.5,
            output_face_blendshapes=False,
            output_facial_transformation_matrixes=False
        )
        
        # Initialize face landmarker
        try:
            self.face_landmarker = vision.FaceLandmarker.create_from_options(options)
        except Exception as e:
            # If model download fails, use LIVE_STREAM mode with callback
            print(f"Warning: Could not initialize VIDEO mode: {e}")
            print("Falling back to IMAGE mode...")
            options = vision.FaceLandmarkerOptions(
                base_options=base_options,
                running_mode=vision.RunningMode.IMAGE,
                num_faces=1,
                min_face_detection_confidence=0.5,
                min_face_presence_confidence=0.5,
                min_tracking_confidence=0.5
            )
            self.face_landmarker = vision.FaceLandmarker.create_from_options(options)
            self.running_mode = vision.RunningMode.IMAGE
        else:
            self.running_mode = vision.RunningMode.VIDEO
        
        self.frame_timestamp_ms = 0
        
        # Define landmark indices for left and right eyes
        # MediaPipe Face Mesh has 468 landmarks, these are the key eye points
        self.LEFT_EYE_INDICES = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
        self.RIGHT_EYE_INDICES = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
        
        # Iris landmarks (provided by refine_landmarks=True)
        self.LEFT_IRIS = [474, 475, 476, 477]
        self.RIGHT_IRIS = [469, 470, 471, 472]
        
        # Eye closure detection landmarks (upper and lower eyelid)
        self.LEFT_EYE_VERTICAL = [159, 145]  # Top and bottom
        self.RIGHT_EYE_VERTICAL = [386, 374]
        
        # Eye horizontal landmarks (for width measurement)
        self.LEFT_EYE_HORIZONTAL = [33, 133]  # Left and right corners
        self.RIGHT_EYE_HORIZONTAL = [362, 263]
        
    def process_frame(self, frame):
        """
        Process a video frame and extract facial landmarks
        
        Args:
            frame: BGR image from webcam
            
        Returns:
            results: MediaPipe face landmarker results object
        """
        # Convert BGR to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        
        # Process based on running mode
        if self.running_mode == vision.RunningMode.VIDEO:
            self.frame_timestamp_ms += 33  # Approximately 30 FPS
            results = self.face_landmarker.detect_for_video(mp_image, self.frame_timestamp_ms)
        else:
            results = self.face_landmarker.detect(mp_image)
        
        return results
    
    def get_landmark_coords(self, landmarks, index, frame_shape):
        """
        Get normalized coordinates of a specific landmark
        
        Args:
            landmarks: Face landmarks list
            index: Index of the landmark
            frame_shape: Shape of the frame (height, width, channels)
            
        Returns:
            tuple: (x, y) pixel coordinates
        """
        h, w = frame_shape[:2]
        landmark = landmarks[index]
        x = int(landmark.x * w)
        y = int(landmark.y * h)
        return (x, y)
    
    def calculate_ear(self, landmarks, eye_vertical, eye_horizontal, frame_shape):
        """
        Calculate Eye Aspect Ratio (EAR) for blink detection
        
        EAR = (vertical_distance) / (horizontal_distance)
        When eye is open, EAR is relatively constant
        When eye blinks, EAR drops significantly
        
        Args:
            landmarks: Face mesh landmarks
            eye_vertical: Indices for top and bottom of eye
            eye_horizontal: Indices for left and right corners of eye
            frame_shape: Shape of the frame
            
        Returns:
            float: Eye Aspect Ratio
        """
        # Get vertical distance (eye height)
        top = self.get_landmark_coords(landmarks, eye_vertical[0], frame_shape)
        bottom = self.get_landmark_coords(landmarks, eye_vertical[1], frame_shape)
        vertical_dist = np.linalg.norm(np.array(top) - np.array(bottom))
        
        # Get horizontal distance (eye width)
        left = self.get_landmark_coords(landmarks, eye_horizontal[0], frame_shape)
        right = self.get_landmark_coords(landmarks, eye_horizontal[1], frame_shape)
        horizontal_dist = np.linalg.norm(np.array(left) - np.array(right))
        
        # Calculate ratio
        if horizontal_dist == 0:
            return 0
        ear = vertical_dist / horizontal_dist
        return ear
    
    def get_eye_aspect_ratios(self, landmarks, frame_shape):
        """
        Get EAR for both eyes
        
        Args:
            landmarks: Face mesh landmarks
            frame_shape: Shape of the frame
            
        Returns:
            tuple: (left_ear, right_ear)
        """
        left_ear = self.calculate_ear(
            landmarks, 
            self.LEFT_EYE_VERTICAL, 
            self.LEFT_EYE_HORIZONTAL, 
            frame_shape
        )
        right_ear = self.calculate_ear(
            landmarks, 
            self.RIGHT_EYE_VERTICAL, 
            self.RIGHT_EYE_HORIZONTAL, 
            frame_shape
        )
        return left_ear, right_ear
    
    def get_iris_positions(self, landmarks, frame_shape):
        """
        Get the center position of both irises
        
        Args:
            landmarks: Face mesh landmarks
            frame_shape: Shape of the frame
            
        Returns:
            tuple: ((left_iris_x, left_iris_y), (right_iris_x, right_iris_y))
        """
        # Calculate left iris center
        left_iris_coords = [self.get_landmark_coords(landmarks, idx, frame_shape) 
                           for idx in self.LEFT_IRIS]
        left_iris_center = np.mean(left_iris_coords, axis=0).astype(int)
        
        # Calculate right iris center
        right_iris_coords = [self.get_landmark_coords(landmarks, idx, frame_shape) 
                            for idx in self.RIGHT_IRIS]
        right_iris_center = np.mean(right_iris_coords, axis=0).astype(int)
        
        return tuple(left_iris_center), tuple(right_iris_center)
    
    def get_gaze_ratio(self, landmarks, eye_horizontal, iris_indices, frame_shape):
        """
        Calculate gaze ratio to determine if looking left/right
        
        Ratio < 0.4: Looking left
        Ratio > 0.6: Looking right
        0.4 <= Ratio <= 0.6: Looking center
        
        Args:
            landmarks: Face mesh landmarks
            eye_horizontal: Indices for left and right corners of eye
            iris_indices: Indices for iris landmarks
            frame_shape: Shape of the frame
            
        Returns:
            float: Gaze ratio (0 to 1)
        """
        # Get eye corners
        left_corner = self.get_landmark_coords(landmarks, eye_horizontal[0], frame_shape)
        right_corner = self.get_landmark_coords(landmarks, eye_horizontal[1], frame_shape)
        
        # Get iris center
        iris_coords = [self.get_landmark_coords(landmarks, idx, frame_shape) 
                      for idx in iris_indices]
        iris_center = np.mean(iris_coords, axis=0)
        
        # Calculate distances
        left_dist = np.linalg.norm(iris_center - np.array(left_corner))
        right_dist = np.linalg.norm(iris_center - np.array(right_corner))
        
        # Calculate ratio
        total_dist = left_dist + right_dist
        if total_dist == 0:
            return 0.5
        ratio = left_dist / total_dist
        return ratio
    
    def get_gaze_ratios(self, landmarks, frame_shape):
        """
        Get gaze ratios for both eyes
        
        Args:
            landmarks: Face mesh landmarks
            frame_shape: Shape of the frame
            
        Returns:
            tuple: (left_gaze_ratio, right_gaze_ratio)
        """
        left_ratio = self.get_gaze_ratio(
            landmarks, 
            self.LEFT_EYE_HORIZONTAL, 
            self.LEFT_IRIS, 
            frame_shape
        )
        right_ratio = self.get_gaze_ratio(
            landmarks, 
            self.RIGHT_EYE_HORIZONTAL, 
            self.RIGHT_IRIS, 
            frame_shape
        )
        return left_ratio, right_ratio
    
    def draw_eye_landmarks(self, frame, landmarks, frame_shape):
        """
        Draw eye landmarks on the frame for visualization
        
        Args:
            frame: The video frame to draw on
            landmarks: Face mesh landmarks
            frame_shape: Shape of the frame
        """
        # Draw left eye
        for idx in self.LEFT_EYE_INDICES:
            coord = self.get_landmark_coords(landmarks, idx, frame_shape)
            cv2.circle(frame, coord, 1, (0, 255, 0), -1)
        
        # Draw right eye
        for idx in self.RIGHT_EYE_INDICES:
            coord = self.get_landmark_coords(landmarks, idx, frame_shape)
            cv2.circle(frame, coord, 1, (0, 255, 0), -1)
        
        # Draw iris landmarks
        for idx in self.LEFT_IRIS + self.RIGHT_IRIS:
            coord = self.get_landmark_coords(landmarks, idx, frame_shape)
            cv2.circle(frame, coord, 2, (255, 0, 0), -1)
    
    def release(self):
        """Clean up resources"""
        self.face_landmarker.close()
