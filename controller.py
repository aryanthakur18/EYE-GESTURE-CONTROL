"""
Controller Module
Maps eye gestures to system actions using PyAutoGUI
"""

import pyautogui
import time


class GestureController:
    """
    Controls system actions based on detected eye gestures
    """
    
    def __init__(self):
        """Initialize controller with PyAutoGUI settings"""
        
        # PyAutoGUI safety settings
        pyautogui.FAILSAFE = True  # Move mouse to corner to abort
        pyautogui.PAUSE = 0.1  # Pause between PyAutoGUI commands
        
        # Action cooldown tracking
        self.last_action_time = {}
        self.action_cooldown = 0.3  # Minimum seconds between same actions
        
        # Scroll settings
        self.scroll_amount = 3  # Scroll sensitivity
        
        # Current gaze tracking
        self.current_gaze = "center"
        self.gaze_start_time = None
        self.continuous_gaze_threshold = 0.8  # Seconds to hold gaze for action
        
        # Action status for UI feedback
        self.last_action = None
        self.last_action_time_stamp = 0
        
    def execute_double_blink(self):
        """
        Execute mouse click action for double blink gesture
        """
        if self._is_action_allowed("double_blink"):
            try:
                pyautogui.click()
                self._update_last_action("Mouse Click")
                print("Action: Mouse Click")
                return True
            except Exception as e:
                print(f"Error executing click: {e}")
                return False
        return False
    
    def execute_look_left(self):
        """
        Execute left arrow key press for looking left gesture
        """
        if self._is_action_allowed("look_left"):
            try:
                pyautogui.press('left')
                self._update_last_action("Left Arrow")
                print("Action: Left Arrow")
                return True
            except Exception as e:
                print(f"Error pressing left arrow: {e}")
                return False
        return False
    
    def execute_look_right(self):
        """
        Execute right arrow key press for looking right gesture
        """
        if self._is_action_allowed("look_right"):
            try:
                pyautogui.press('right')
                self._update_last_action("Right Arrow")
                print("Action: Right Arrow")
                return True
            except Exception as e:
                print(f"Error pressing right arrow: {e}")
                return False
        return False
    
    def execute_look_up(self):
        """
        Execute scroll up action for looking up gesture
        """
        if self._is_action_allowed("look_up"):
            try:
                pyautogui.scroll(self.scroll_amount)
                self._update_last_action("Scroll Up")
                print("Action: Scroll Up")
                return True
            except Exception as e:
                print(f"Error scrolling up: {e}")
                return False
        return False
    
    def execute_look_down(self):
        """
        Execute scroll down action for looking down gesture
        """
        if self._is_action_allowed("look_down"):
            try:
                pyautogui.scroll(-self.scroll_amount)
                self._update_last_action("Scroll Down")
                print("Action: Scroll Down")
                return True
            except Exception as e:
                print(f"Error scrolling down: {e}")
                return False
        return False
    
    def process_gaze(self, gaze_direction):
        """
        Process continuous gaze direction and trigger actions
        Requires user to hold gaze for a duration before triggering
        
        Args:
            gaze_direction: Current gaze direction (left, right, up, down, center)
            
        Returns:
            bool: True if action was executed
        """
        current_time = time.time()
        
        # If gaze changed, reset timer
        if gaze_direction != self.current_gaze:
            self.current_gaze = gaze_direction
            self.gaze_start_time = current_time
            return False
        
        # If looking at center, no action needed
        if gaze_direction == "center" or gaze_direction == "calibrating":
            return False
        
        # Check if gaze held long enough
        if self.gaze_start_time is None:
            self.gaze_start_time = current_time
            return False
        
        gaze_duration = current_time - self.gaze_start_time
        
        # Trigger action if gaze held long enough
        if gaze_duration >= self.continuous_gaze_threshold:
            action_executed = False
            
            if gaze_direction == "left":
                action_executed = self.execute_look_left()
            elif gaze_direction == "right":
                action_executed = self.execute_look_right()
            elif gaze_direction == "up":
                action_executed = self.execute_look_up()
            elif gaze_direction == "down":
                action_executed = self.execute_look_down()
            
            # Reset timer after action
            if action_executed:
                self.gaze_start_time = current_time
            
            return action_executed
        
        return False
    
    def process_double_blink(self, is_double_blink):
        """
        Process double blink gesture
        
        Args:
            is_double_blink: True if double blink detected
            
        Returns:
            bool: True if action was executed
        """
        if is_double_blink:
            return self.execute_double_blink()
        return False
    
    def _is_action_allowed(self, action_name):
        """
        Check if enough time has passed since last execution of this action
        
        Args:
            action_name: Name of the action
            
        Returns:
            bool: True if action can be executed
        """
        current_time = time.time()
        
        if action_name not in self.last_action_time:
            self.last_action_time[action_name] = current_time
            return True
        
        time_since_last = current_time - self.last_action_time[action_name]
        
        if time_since_last >= self.action_cooldown:
            self.last_action_time[action_name] = current_time
            return True
        
        return False
    
    def _update_last_action(self, action_name):
        """
        Update the last action for UI display
        
        Args:
            action_name: Name of the action executed
        """
        self.last_action = action_name
        self.last_action_time_stamp = time.time()
    
    def get_last_action(self, max_age=2.0):
        """
        Get the last action performed (if recent enough)
        
        Args:
            max_age: Maximum age in seconds for action to be considered recent
            
        Returns:
            str or None: Last action name if recent, None otherwise
        """
        if self.last_action is None:
            return None
        
        current_time = time.time()
        age = current_time - self.last_action_time_stamp
        
        if age <= max_age:
            return self.last_action
        
        return None
    
    def set_scroll_sensitivity(self, amount):
        """
        Adjust scroll sensitivity
        
        Args:
            amount: Scroll amount (higher = faster scrolling)
        """
        self.scroll_amount = max(1, min(10, amount))
    
    def set_gaze_threshold(self, threshold):
        """
        Adjust how long user needs to hold gaze before action triggers
        
        Args:
            threshold: Time in seconds
        """
        self.continuous_gaze_threshold = max(0.3, min(2.0, threshold))
    
    def reset_state(self):
        """Reset controller state"""
        self.current_gaze = "center"
        self.gaze_start_time = None
        self.last_action = None
