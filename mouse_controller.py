"""
Enhanced Mouse Controller
Provides smooth mouse pointer control using eye gaze
"""

import pyautogui
import numpy as np
import time


class EyeMouseController:
    """
    Advanced mouse control using eye tracking with smooth movements
    """
    
    def __init__(self):
        """Initialize mouse controller"""
        
        # PyAutoGUI settings
        pyautogui.FAILSAFE = True
        
        # Screen dimensions
        self.screen_width, self.screen_height = pyautogui.size()
        
        # Mouse control modes
        self.MOUSE_MODES = {
            'GAZE_POSITION': 'Direct Gaze Positioning',
            'DIRECTIONAL': 'Directional Movement',
            'HYBRID': 'Hybrid Control'
        }
        
        self.mouse_mode = 'DIRECTIONAL'  # Default mode
        
        # Movement settings for directional mode
        self.move_speed = 20  # Pixels per movement
        self.fast_move_speed = 40  # Faster movement
        self.move_cooldown = 0.05  # Very responsive
        
        # Gaze position mode settings
        self.smoothing_factor = 0.3  # For smooth cursor movement
        self.previous_mouse_pos = None
        self.gaze_zone_divisions = 9  # Divide screen into zones
        
        # Click settings - MORE RESPONSIVE
        self.click_cooldown = 0.4  # Faster clicking
        self.last_click_time = 0
        
        # State tracking
        self.last_move_time = {}
        self.current_gaze = "center"
        self.gaze_start_time = None
        self.movement_threshold = 0.15  # Time to hold gaze before moving
        
        # Action feedback
        self.last_action = None
        self.last_action_time = 0
        
        # Mouse state
        self.mouse_active = True
        
    def set_mouse_mode(self, mode):
        """
        Change mouse control mode
        
        Args:
            mode: 'GAZE_POSITION', 'DIRECTIONAL', or 'HYBRID'
        """
        if mode in self.MOUSE_MODES:
            self.mouse_mode = mode
            self.last_action = f"Mouse: {self.MOUSE_MODES[mode]}"
            self.last_action_time = time.time()
            print(f"\n>>> Mouse Mode: {self.MOUSE_MODES[mode]} <<<\n")
            return True
        return False
    
    def cycle_mouse_mode(self):
        """Cycle through mouse control modes"""
        modes = list(self.MOUSE_MODES.keys())
        current_index = modes.index(self.mouse_mode)
        next_index = (current_index + 1) % len(modes)
        self.set_mouse_mode(modes[next_index])
    
    def process_gaze_for_mouse(self, gaze_direction, left_gaze_ratio, right_gaze_ratio, 
                               left_ear, right_ear, frame_shape):
        """
        Process gaze and move mouse cursor accordingly
        
        Args:
            gaze_direction: Detected gaze direction (left, right, up, down, center)
            left_gaze_ratio: Left eye gaze ratio
            right_gaze_ratio: Right eye gaze ratio
            left_ear: Left eye aspect ratio
            right_ear: Right eye aspect ratio
            frame_shape: Frame dimensions
            
        Returns:
            bool: True if mouse was moved
        """
        if not self.mouse_active:
            return False
        
        if self.mouse_mode == 'DIRECTIONAL':
            return self._directional_movement(gaze_direction)
        elif self.mouse_mode == 'GAZE_POSITION':
            return self._gaze_position_movement(left_gaze_ratio, right_gaze_ratio, 
                                                left_ear, right_ear)
        elif self.mouse_mode == 'HYBRID':
            return self._hybrid_movement(gaze_direction, left_gaze_ratio, right_gaze_ratio)
        
        return False
    
    def _directional_movement(self, gaze_direction):
        """
        Move mouse based on gaze direction (most intuitive for beginners)
        
        Args:
            gaze_direction: Current gaze direction
            
        Returns:
            bool: True if mouse was moved
        """
        current_time = time.time()
        
        # Update gaze tracking
        if gaze_direction != self.current_gaze:
            self.current_gaze = gaze_direction
            self.gaze_start_time = current_time
            return False
        
        # Don't move for center or calibrating
        if gaze_direction in ["center", "calibrating"]:
            return False
        
        # Check if gaze held long enough
        if self.gaze_start_time is None:
            self.gaze_start_time = current_time
            return False
        
        gaze_duration = current_time - self.gaze_start_time
        
        if gaze_duration >= self.movement_threshold:
            # Use fast speed if held longer
            speed = self.fast_move_speed if gaze_duration > 0.5 else self.move_speed
            
            action_key = f"move_{gaze_direction}"
            if self._is_move_allowed(action_key):
                moved = self._move_cursor_direction(gaze_direction, speed)
                if moved:
                    self.gaze_start_time = current_time
                return moved
        
        return False
    
    def _gaze_position_movement(self, left_gaze_ratio, right_gaze_ratio, left_ear, right_ear):
        """
        Move mouse to position based on gaze (more advanced)
        
        Args:
            left_gaze_ratio: Left eye horizontal gaze ratio
            right_gaze_ratio: Right eye horizontal gaze ratio
            left_ear: Left eye aspect ratio
            right_ear: Right eye aspect ratio
            
        Returns:
            bool: True if mouse was moved
        """
        # Average the gaze ratios
        avg_horizontal = (left_gaze_ratio + right_gaze_ratio) / 2.0
        avg_vertical = (left_ear + right_ear) / 2.0
        
        # Map to screen coordinates (with margins)
        margin_x = self.screen_width * 0.1
        margin_y = self.screen_height * 0.1
        
        # Horizontal: 0.3 to 0.7 gaze ratio maps to screen width
        h_range_min, h_range_max = 0.3, 0.7
        if avg_horizontal < h_range_min:
            avg_horizontal = h_range_min
        elif avg_horizontal > h_range_max:
            avg_horizontal = h_range_max
        
        normalized_h = (avg_horizontal - h_range_min) / (h_range_max - h_range_min)
        target_x = margin_x + normalized_h * (self.screen_width - 2 * margin_x)
        
        # Vertical: use EAR with calibrated baseline
        # This is simplified - might need calibration
        v_range_min, v_range_max = 0.15, 0.25
        if avg_vertical < v_range_min:
            avg_vertical = v_range_min
        elif avg_vertical > v_range_max:
            avg_vertical = v_range_max
        
        normalized_v = (avg_vertical - v_range_min) / (v_range_max - v_range_min)
        target_y = margin_y + (1 - normalized_v) * (self.screen_height - 2 * margin_y)
        
        # Smooth movement to target position
        current_x, current_y = pyautogui.position()
        
        if self.previous_mouse_pos is None:
            self.previous_mouse_pos = (current_x, current_y)
        
        # Apply smoothing
        smooth_x = current_x + self.smoothing_factor * (target_x - current_x)
        smooth_y = current_y + self.smoothing_factor * (target_y - current_y)
        
        # Only move if change is significant
        distance = np.sqrt((smooth_x - current_x)**2 + (smooth_y - current_y)**2)
        
        if distance > 5:  # Minimum movement threshold
            try:
                pyautogui.moveTo(int(smooth_x), int(smooth_y), duration=0.05)
                self.previous_mouse_pos = (smooth_x, smooth_y)
                return True
            except Exception as e:
                print(f"Mouse move error: {e}")
                return False
        
        return False
    
    def _hybrid_movement(self, gaze_direction, left_gaze_ratio, right_gaze_ratio):
        """
        Hybrid: Use directional for large movements, position for fine control
        
        Args:
            gaze_direction: Current gaze direction
            left_gaze_ratio: Left eye gaze ratio
            right_gaze_ratio: Right eye gaze ratio
            
        Returns:
            bool: True if mouse was moved
        """
        # Use directional movement for now (can be enhanced)
        return self._directional_movement(gaze_direction)
    
    def _move_cursor_direction(self, direction, speed):
        """
        Move cursor in specified direction
        
        Args:
            direction: left, right, up, down
            speed: Movement speed in pixels
            
        Returns:
            bool: True if successful
        """
        try:
            current_x, current_y = pyautogui.position()
            
            if direction == "left":
                new_x = max(0, current_x - speed)
                new_y = current_y
                self._update_last_action("← Left")
            elif direction == "right":
                new_x = min(self.screen_width - 1, current_x + speed)
                new_y = current_y
                self._update_last_action("→ Right")
            elif direction == "up":
                new_x = current_x
                new_y = max(0, current_y - speed)
                self._update_last_action("↑ Up")
            elif direction == "down":
                new_x = current_x
                new_y = min(self.screen_height - 1, current_y + speed)
                self._update_last_action("↓ Down")
            else:
                return False
            
            pyautogui.moveTo(new_x, new_y, duration=0.05)
            return True
            
        except Exception as e:
            print(f"Error moving cursor: {e}")
            return False
    
    def click(self):
        """
        Perform mouse click
        
        Returns:
            bool: True if click executed
        """
        current_time = time.time()
        
        if current_time - self.last_click_time >= self.click_cooldown:
            try:
                pyautogui.click()
                self.last_click_time = current_time
                self._update_last_action("🖱️ Click")
                print("Action: Mouse Click")
                return True
            except Exception as e:
                print(f"Click error: {e}")
                return False
        
        return False
    
    def right_click(self):
        """Perform right click"""
        try:
            pyautogui.rightClick()
            self._update_last_action("Right Click")
            print("Action: Right Click")
            return True
        except Exception as e:
            print(f"Right click error: {e}")
            return False
    
    def double_click(self):
        """Perform double click"""
        try:
            pyautogui.doubleClick()
            self._update_last_action("Double Click")
            print("Action: Double Click")
            return True
        except Exception as e:
            print(f"Double click error: {e}")
            return False
    
    def scroll(self, amount):
        """
        Scroll up or down
        
        Args:
            amount: Positive for up, negative for down
        """
        try:
            pyautogui.scroll(amount)
            direction = "Scroll Up" if amount > 0 else "Scroll Down"
            self._update_last_action(direction)
            return True
        except Exception as e:
            print(f"Scroll error: {e}")
            return False
    
    def _is_move_allowed(self, action_key):
        """
        Check if mouse movement is allowed (cooldown)
        
        Args:
            action_key: Action identifier
            
        Returns:
            bool: True if allowed
        """
        current_time = time.time()
        
        if action_key not in self.last_move_time:
            self.last_move_time[action_key] = current_time
            return True
        
        time_since_last = current_time - self.last_move_time[action_key]
        
        if time_since_last >= self.move_cooldown:
            self.last_move_time[action_key] = current_time
            return True
        
        return False
    
    def _update_last_action(self, action_name):
        """Update last action for UI feedback"""
        self.last_action = action_name
        self.last_action_time = time.time()
    
    def get_last_action(self, max_age=1.0):
        """
        Get last action if recent
        
        Args:
            max_age: Maximum age in seconds
            
        Returns:
            str or None: Action name if recent
        """
        if self.last_action is None:
            return None
        
        current_time = time.time()
        age = current_time - self.last_action_time
        
        if age <= max_age:
            return self.last_action
        
        return None
    
    def get_mouse_info(self):
        """
        Get current mouse position and mode info
        
        Returns:
            dict: Mouse information
        """
        x, y = pyautogui.position()
        return {
            'x': x,
            'y': y,
            'mode': self.MOUSE_MODES[self.mouse_mode],
            'active': self.mouse_active
        }
    
    def set_speed(self, speed):
        """Set movement speed"""
        self.move_speed = max(5, min(50, speed))
        self.fast_move_speed = self.move_speed * 2
    
    def toggle_active(self):
        """Toggle mouse control on/off"""
        self.mouse_active = not self.mouse_active
        status = "Enabled" if self.mouse_active else "Disabled"
        self._update_last_action(f"Mouse {status}")
        print(f"Mouse control: {status}")
        return self.mouse_active
    
    def reset_state(self):
        """Reset controller state"""
        self.current_gaze = "center"
        self.gaze_start_time = None
        self.previous_mouse_pos = None
        self.last_action = None
