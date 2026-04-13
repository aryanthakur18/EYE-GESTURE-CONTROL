"""
Gesture Detector Module
Detects eye gestures including blinks and gaze directions
"""

import time
import numpy as np


class GestureDetector:
    """
    Detects eye gestures like blinks and gaze directions
    """
    
    def __init__(self):
        """Initialize gesture detection parameters"""
        
        # Blink detection parameters - MORE RESPONSIVE
        self.EAR_THRESHOLD = 0.19  # Higher threshold for easier blink detection
        self.BLINK_FRAMES = 1  # Reduced for faster blink response
        
        # Gaze direction thresholds - MORE RESPONSIVE
        self.GAZE_LEFT_THRESHOLD = 0.42  # Easier to trigger left gaze
        self.GAZE_RIGHT_THRESHOLD = 0.58  # Easier to trigger right gaze
        self.GAZE_VERTICAL_THRESHOLD = 0.05  # More sensitive vertical detection
        
        # State tracking
        self.blink_counter = 0
        self.is_blinking = False
        self.last_blink_time = 0
        self.blink_count = 0
        self.double_blink_window = 0.5  # Faster double blink detection
        
        # Gaze state
        self.current_gaze = "center"
        self.previous_gaze = "center"
        self.gaze_stable_frames = 0
        self.GAZE_STABLE_THRESHOLD = 2  # Even fewer frames for instant response
        
        # Vertical gaze baseline
        self.baseline_vertical_position = None
        self.vertical_calibration_frames = 30
        self.calibration_counter = 0
        self.vertical_positions = []
        
        # Gesture cooldown to prevent repeated triggers
        self.last_gesture_time = {}
        self.gesture_cooldown = 0.3  # Faster gesture response
        
    def detect_blink(self, left_ear, right_ear):
        """
        Detect eye blinks using Eye Aspect Ratio (EAR)
        
        Args:
            left_ear: Eye Aspect Ratio for left eye
            right_ear: Eye Aspect Ratio for right eye
            
        Returns:
            bool: True if blink detected, False otherwise
        """
        # Average EAR for both eyes
        avg_ear = (left_ear + right_ear) / 2.0
        
        # Check if eyes are closed
        if avg_ear < self.EAR_THRESHOLD:
            self.blink_counter += 1
        else:
            # Eyes opened after being closed
            if self.blink_counter >= self.BLINK_FRAMES:
                # Valid blink detected
                current_time = time.time()
                
                # Track blinks for double blink detection
                if current_time - self.last_blink_time < self.double_blink_window:
                    self.blink_count += 1
                else:
                    self.blink_count = 1
                
                self.last_blink_time = current_time
                self.blink_counter = 0
                return True
            
            self.blink_counter = 0
        
        return False
    
    def detect_double_blink(self):
        """
        Detect if user performed a double blink
        
        Returns:
            bool: True if double blink detected
        """
        current_time = time.time()
        
        # Check if we have 2 blinks within the time window
        if self.blink_count >= 2:
            if current_time - self.last_blink_time < self.double_blink_window:
                self.blink_count = 0  # Reset after detection
                return True
        
        # Reset blink count if window expired
        if current_time - self.last_blink_time > self.double_blink_window:
            self.blink_count = 0
        
        return False
    
    def calibrate_vertical_gaze(self, left_ear, right_ear):
        """
        Calibrate baseline vertical eye position during startup
        
        Args:
            left_ear: Eye Aspect Ratio for left eye
            right_ear: Eye Aspect Ratio for right eye
            
        Returns:
            bool: True if calibration complete
        """
        if self.calibration_counter < self.vertical_calibration_frames:
            avg_ear = (left_ear + right_ear) / 2.0
            self.vertical_positions.append(avg_ear)
            self.calibration_counter += 1
            return False
        elif self.baseline_vertical_position is None:
            # Calculate baseline
            self.baseline_vertical_position = np.mean(self.vertical_positions)
            return True
        return True
    
    def detect_gaze_direction(self, left_gaze_ratio, right_gaze_ratio, left_ear, right_ear):
        """
        Detect gaze direction (left, right, up, down, center)
        
        Args:
            left_gaze_ratio: Gaze ratio for left eye (0-1)
            right_gaze_ratio: Gaze ratio for right eye (0-1)
            left_ear: Eye Aspect Ratio for left eye
            right_ear: Eye Aspect Ratio for right eye
            
        Returns:
            str: Detected gaze direction
        """
        # Calibrate vertical gaze if not done
        if not self.calibrate_vertical_gaze(left_ear, right_ear):
            return "calibrating"
        
        # Average gaze ratio from both eyes
        avg_gaze_ratio = (left_gaze_ratio + right_gaze_ratio) / 2.0
        avg_ear = (left_ear + right_ear) / 2.0
        
        # Determine horizontal direction
        horizontal_direction = "center"
        if avg_gaze_ratio < self.GAZE_LEFT_THRESHOLD:
            horizontal_direction = "left"
        elif avg_gaze_ratio > self.GAZE_RIGHT_THRESHOLD:
            horizontal_direction = "right"
        
        # Determine vertical direction
        vertical_direction = "center"
        if self.baseline_vertical_position is not None:
            vertical_diff = avg_ear - self.baseline_vertical_position
            
            # Looking up = eyes more open (higher EAR)
            # Looking down = eyes more closed (lower EAR)
            if vertical_diff > self.GAZE_VERTICAL_THRESHOLD:
                vertical_direction = "up"
            elif vertical_diff < -self.GAZE_VERTICAL_THRESHOLD:
                vertical_direction = "down"
        
        # Prioritize vertical over horizontal (more distinct gestures)
        if vertical_direction != "center":
            detected_direction = vertical_direction
        else:
            detected_direction = horizontal_direction
        
        # Require stable gaze to avoid jitter
        if detected_direction == self.previous_gaze:
            self.gaze_stable_frames += 1
        else:
            self.gaze_stable_frames = 0
            self.previous_gaze = detected_direction
        
        # Only update current gaze if stable enough
        if self.gaze_stable_frames >= self.GAZE_STABLE_THRESHOLD:
            self.current_gaze = detected_direction
        
        return self.current_gaze
    
    def is_gesture_allowed(self, gesture_name):
        """
        Check if enough time has passed since last trigger of this gesture
        Prevents rapid repeated triggering
        
        Args:
            gesture_name: Name of the gesture
            
        Returns:
            bool: True if gesture can be triggered
        """
        current_time = time.time()
        
        if gesture_name not in self.last_gesture_time:
            self.last_gesture_time[gesture_name] = current_time
            return True
        
        time_since_last = current_time - self.last_gesture_time[gesture_name]
        
        if time_since_last >= self.gesture_cooldown:
            self.last_gesture_time[gesture_name] = current_time
            return True
        
        return False
    
    def reset_gesture_state(self):
        """Reset all gesture tracking state"""
        self.blink_counter = 0
        self.is_blinking = False
        self.blink_count = 0
        self.gaze_stable_frames = 0
        self.current_gaze = "center"
        self.previous_gaze = "center"
    
    def get_calibration_progress(self):
        """
        Get calibration progress percentage
        
        Returns:
            float: Progress as percentage (0-100)
        """
        if self.calibration_counter >= self.vertical_calibration_frames:
            return 100.0
        return (self.calibration_counter / self.vertical_calibration_frames) * 100
