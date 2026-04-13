"""
Enhanced Laptop Controller Module
Maps eye gestures to laptop-specific actions and provides application modes
"""

import pyautogui
import time


class LaptopController:
    """
    Enhanced controller for laptop applications with multiple modes
    """
    
    def __init__(self):
        """Initialize laptop controller with multiple modes"""
        
        # PyAutoGUI safety settings
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.05
        
        # Available modes
        self.MODES = {
            'GENERAL': 'General Mode',
            'BROWSER': 'Browser Mode',
            'VIDEO': 'Video Player Mode',
            'PRESENTATION': 'Presentation Mode',
            'MOUSE': 'Mouse Control Mode'
        }
        
        self.current_mode = 'GENERAL'
        
        # Action cooldown tracking - MORE RESPONSIVE
        self.last_action_time = {}
        self.action_cooldown = 0.3  # Reduced cooldown for faster response
        
        # Mouse control settings
        self.mouse_speed = 15  # Pixels per movement
        self.mouse_enabled = False
        self.screen_width, self.screen_height = pyautogui.size()
        
        # Scroll settings
        self.scroll_amount = 2
        
        # Current gaze tracking
        self.current_gaze = "center"
        self.gaze_start_time = None
        self.gaze_hold_threshold = 0.7  # Faster hold time for laptop
        
        # Action status
        self.last_action = None
        self.last_action_time_stamp = 0
        
    def set_mode(self, mode):
        """
        Change control mode
        
        Args:
            mode: Mode name from MODES dictionary
        """
        if mode in self.MODES:
            self.current_mode = mode
            self.last_action = f"Mode: {self.MODES[mode]}"
            self.last_action_time_stamp = time.time()
            print(f"\n>>> Switched to {self.MODES[mode]} <<<\n")
            return True
        return False
    
    def cycle_mode(self):
        """Cycle through available modes"""
        modes = list(self.MODES.keys())
        current_index = modes.index(self.current_mode)
        next_index = (current_index + 1) % len(modes)
        self.set_mode(modes[next_index])
    
    # ==================== GENERAL MODE ACTIONS ====================
    
    def execute_double_blink_general(self):
        """Double blink in general mode - mouse click"""
        if self._is_action_allowed("double_blink_general"):
            try:
                pyautogui.click()
                self._update_last_action("Click")
                return True
            except Exception as e:
                print(f"Error: {e}")
                return False
        return False
    
    def execute_look_left_general(self):
        """Look left in general mode - previous (Alt+Left)"""
        if self._is_action_allowed("look_left_general"):
            try:
                pyautogui.hotkey('alt', 'left')
                self._update_last_action("Back")
                return True
            except Exception as e:
                print(f"Error: {e}")
                return False
        return False
    
    def execute_look_right_general(self):
        """Look right in general mode - next (Alt+Right)"""
        if self._is_action_allowed("look_right_general"):
            try:
                pyautogui.hotkey('alt', 'right')
                self._update_last_action("Forward")
                return True
            except Exception as e:
                print(f"Error: {e}")
                return False
        return False
    
    # ==================== BROWSER MODE ACTIONS ====================
    
    def execute_look_left_browser(self):
        """Look left in browser mode - previous tab"""
        if self._is_action_allowed("look_left_browser"):
            try:
                pyautogui.hotkey('ctrl', 'shift', 'tab')
                self._update_last_action("Previous Tab")
                return True
            except Exception as e:
                print(f"Error: {e}")
                return False
        return False
    
    def execute_look_right_browser(self):
        """Look right in browser mode - next tab"""
        if self._is_action_allowed("look_right_browser"):
            try:
                pyautogui.hotkey('ctrl', 'tab')
                self._update_last_action("Next Tab")
                return True
            except Exception as e:
                print(f"Error: {e}")
                return False
        return False
    
    def execute_double_blink_browser(self):
        """Double blink in browser mode - new tab"""
        if self._is_action_allowed("double_blink_browser"):
            try:
                pyautogui.hotkey('ctrl', 't')
                self._update_last_action("New Tab")
                return True
            except Exception as e:
                print(f"Error: {e}")
                return False
        return False
    
    # ==================== VIDEO MODE ACTIONS ====================
    
    def execute_double_blink_video(self):
        """Double blink in video mode - play/pause"""
        if self._is_action_allowed("double_blink_video"):
            try:
                pyautogui.press('space')
                self._update_last_action("Play/Pause")
                return True
            except Exception as e:
                print(f"Error: {e}")
                return False
        return False
    
    def execute_look_left_video(self):
        """Look left in video mode - rewind 5s"""
        if self._is_action_allowed("look_left_video"):
            try:
                pyautogui.press('left')
                self._update_last_action("Rewind 5s")
                return True
            except Exception as e:
                print(f"Error: {e}")
                return False
        return False
    
    def execute_look_right_video(self):
        """Look right in video mode - forward 5s"""
        if self._is_action_allowed("look_right_video"):
            try:
                pyautogui.press('right')
                self._update_last_action("Forward 5s")
                return True
            except Exception as e:
                print(f"Error: {e}")
                return False
        return False
    
    # ==================== PRESENTATION MODE ACTIONS ====================
    
    def execute_look_left_presentation(self):
        """Look left in presentation mode - previous slide"""
        if self._is_action_allowed("look_left_presentation"):
            try:
                pyautogui.press('left')
                self._update_last_action("Previous Slide")
                return True
            except Exception as e:
                print(f"Error: {e}")
                return False
        return False
    
    def execute_look_right_presentation(self):
        """Look right in presentation mode - next slide"""
        if self._is_action_allowed("look_right_presentation"):
            try:
                pyautogui.press('right')
                self._update_last_action("Next Slide")
                return True
            except Exception as e:
                print(f"Error: {e}")
                return False
        return False
    
    def execute_double_blink_presentation(self):
        """Double blink in presentation mode - start/stop slideshow"""
        if self._is_action_allowed("double_blink_presentation"):
            try:
                pyautogui.press('f5')
                self._update_last_action("Start/Stop Slideshow")
                return True
            except Exception as e:
                print(f"Error: {e}")
                return False
        return False
    
    # ==================== MOUSE CONTROL MODE ACTIONS ====================
    
    def execute_look_left_mouse(self):
        """Move mouse left"""
        if self._is_action_allowed("look_left_mouse", cooldown=0.1):
            try:
                current_x, current_y = pyautogui.position()
                new_x = max(0, current_x - self.mouse_speed)
                pyautogui.moveTo(new_x, current_y, duration=0.1)
                self._update_last_action("Mouse Left")
                return True
            except Exception as e:
                print(f"Error: {e}")
                return False
        return False
    
    def execute_look_right_mouse(self):
        """Move mouse right"""
        if self._is_action_allowed("look_right_mouse", cooldown=0.1):
            try:
                current_x, current_y = pyautogui.position()
                new_x = min(self.screen_width, current_x + self.mouse_speed)
                pyautogui.moveTo(new_x, current_y, duration=0.1)
                self._update_last_action("Mouse Right")
                return True
            except Exception as e:
                print(f"Error: {e}")
                return False
        return False
    
    def execute_look_up_mouse(self):
        """Move mouse up"""
        if self._is_action_allowed("look_up_mouse", cooldown=0.1):
            try:
                current_x, current_y = pyautogui.position()
                new_y = max(0, current_y - self.mouse_speed)
                pyautogui.moveTo(current_x, new_y, duration=0.1)
                self._update_last_action("Mouse Up")
                return True
            except Exception as e:
                print(f"Error: {e}")
                return False
        return False
    
    def execute_look_down_mouse(self):
        """Move mouse down"""
        if self._is_action_allowed("look_down_mouse", cooldown=0.1):
            try:
                current_x, current_y = pyautogui.position()
                new_y = min(self.screen_height, current_y + self.mouse_speed)
                pyautogui.moveTo(current_x, new_y, duration=0.1)
                self._update_last_action("Mouse Down")
                return True
            except Exception as e:
                print(f"Error: {e}")
                return False
        return False
    
    def execute_double_blink_mouse(self):
        """Double blink in mouse mode - click"""
        if self._is_action_allowed("double_blink_mouse"):
            try:
                pyautogui.click()
                self._update_last_action("Mouse Click")
                return True
            except Exception as e:
                print(f"Error: {e}")
                return False
        return False
    
    # ==================== UNIVERSAL SCROLL ACTIONS ====================
    
    def execute_scroll_up(self):
        """Scroll up - works in all modes"""
        if self._is_action_allowed("scroll_up", cooldown=0.3):
            try:
                pyautogui.scroll(self.scroll_amount)
                self._update_last_action("Scroll Up")
                return True
            except Exception as e:
                print(f"Error: {e}")
                return False
        return False
    
    def execute_scroll_down(self):
        """Scroll down - works in all modes"""
        if self._is_action_allowed("scroll_down", cooldown=0.3):
            try:
                pyautogui.scroll(-self.scroll_amount)
                self._update_last_action("Scroll Down")
                return True
            except Exception as e:
                print(f"Error: {e}")
                return False
        return False
    
    # ==================== MAIN PROCESSING METHODS ====================
    
    def process_gaze(self, gaze_direction):
        """
        Process gaze based on current mode
        
        Args:
            gaze_direction: Current gaze direction
            
        Returns:
            bool: True if action was executed
        """
        current_time = time.time()
        
        # Reset timer if gaze changed
        if gaze_direction != self.current_gaze:
            self.current_gaze = gaze_direction
            self.gaze_start_time = current_time
            return False
        
        # No action for center or calibrating
        if gaze_direction in ["center", "calibrating"]:
            return False
        
        # Check gaze hold duration
        if self.gaze_start_time is None:
            self.gaze_start_time = current_time
            return False
        
        gaze_duration = current_time - self.gaze_start_time
        
        if gaze_duration >= self.gaze_hold_threshold:
            action_executed = False
            
            # Handle vertical gaze (universal scroll)
            if gaze_direction == "up":
                action_executed = self.execute_scroll_up()
            elif gaze_direction == "down":
                action_executed = self.execute_scroll_down()
            # Handle horizontal gaze (mode-specific)
            elif gaze_direction == "left":
                action_executed = self._execute_left_action()
            elif gaze_direction == "right":
                action_executed = self._execute_right_action()
            
            if action_executed:
                self.gaze_start_time = current_time
            
            return action_executed
        
        return False
    
    def process_double_blink(self, is_double_blink):
        """
        Process double blink based on current mode
        
        Args:
            is_double_blink: True if double blink detected
            
        Returns:
            bool: True if action was executed
        """
        if is_double_blink:
            return self._execute_double_blink_action()
        return False
    
    def _execute_left_action(self):
        """Execute left gaze action based on current mode"""
        if self.current_mode == 'GENERAL':
            return self.execute_look_left_general()
        elif self.current_mode == 'BROWSER':
            return self.execute_look_left_browser()
        elif self.current_mode == 'VIDEO':
            return self.execute_look_left_video()
        elif self.current_mode == 'PRESENTATION':
            return self.execute_look_left_presentation()
        elif self.current_mode == 'MOUSE':
            return self.execute_look_left_mouse()
        return False
    
    def _execute_right_action(self):
        """Execute right gaze action based on current mode"""
        if self.current_mode == 'GENERAL':
            return self.execute_look_right_general()
        elif self.current_mode == 'BROWSER':
            return self.execute_look_right_browser()
        elif self.current_mode == 'VIDEO':
            return self.execute_look_right_video()
        elif self.current_mode == 'PRESENTATION':
            return self.execute_look_right_presentation()
        elif self.current_mode == 'MOUSE':
            return self.execute_look_right_mouse()
        return False
    
    def _execute_double_blink_action(self):
        """Execute double blink action based on current mode"""
        if self.current_mode == 'GENERAL':
            return self.execute_double_blink_general()
        elif self.current_mode == 'BROWSER':
            return self.execute_double_blink_browser()
        elif self.current_mode == 'VIDEO':
            return self.execute_double_blink_video()
        elif self.current_mode == 'PRESENTATION':
            return self.execute_double_blink_presentation()
        elif self.current_mode == 'MOUSE':
            return self.execute_double_blink_mouse()
        return False
    
    # ==================== HELPER METHODS ====================
    
    def _is_action_allowed(self, action_name, cooldown=None):
        """Check if action can be executed"""
        if cooldown is None:
            cooldown = self.action_cooldown
        
        current_time = time.time()
        
        if action_name not in self.last_action_time:
            self.last_action_time[action_name] = current_time
            return True
        
        time_since_last = current_time - self.last_action_time[action_name]
        
        if time_since_last >= cooldown:
            self.last_action_time[action_name] = current_time
            return True
        
        return False
    
    def _update_last_action(self, action_name):
        """Update last action for UI display"""
        self.last_action = action_name
        self.last_action_time_stamp = time.time()
        print(f"Action: {action_name}")
    
    def get_last_action(self, max_age=2.0):
        """Get last action if recent"""
        if self.last_action is None:
            return None
        
        current_time = time.time()
        age = current_time - self.last_action_time_stamp
        
        if age <= max_age:
            return self.last_action
        
        return None
    
    def get_mode_controls(self):
        """
        Get current mode control descriptions
        
        Returns:
            dict: Control descriptions for current mode
        """
        controls = {
            'GENERAL': {
                'left': 'Back (Alt+Left)',
                'right': 'Forward (Alt+Right)',
                'up': 'Scroll Up',
                'down': 'Scroll Down',
                'blink': 'Click'
            },
            'BROWSER': {
                'left': 'Previous Tab',
                'right': 'Next Tab',
                'up': 'Scroll Up',
                'down': 'Scroll Down',
                'blink': 'New Tab'
            },
            'VIDEO': {
                'left': 'Rewind 5s',
                'right': 'Forward 5s',
                'up': 'Scroll Up',
                'down': 'Scroll Down',
                'blink': 'Play/Pause'
            },
            'PRESENTATION': {
                'left': 'Previous Slide',
                'right': 'Next Slide',
                'up': 'Scroll Up',
                'down': 'Scroll Down',
                'blink': 'Start Slideshow'
            },
            'MOUSE': {
                'left': 'Move Left',
                'right': 'Move Right',
                'up': 'Move Up',
                'down': 'Move Down',
                'blink': 'Click'
            }
        }
        return controls.get(self.current_mode, controls['GENERAL'])
    
    def reset_state(self):
        """Reset controller state"""
        self.current_gaze = "center"
        self.gaze_start_time = None
        self.last_action = None
