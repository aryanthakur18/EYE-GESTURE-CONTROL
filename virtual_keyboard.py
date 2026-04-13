"""
Virtual Keyboard Module
Displays on-screen keyboard for hand gesture typing
"""

import cv2
import numpy as np
import pyautogui
import time


class VirtualKeyboard:
    """
    Virtual keyboard for typing with hand gestures
    """
    
    def __init__(self):
        """Initialize virtual keyboard"""
        
        # Keyboard layouts
        self.current_layout = 'lowercase'
        
        self.layouts = {
            'lowercase': [
                ['1', '2', '3', '4', '5', '6', '7', '8', '9', '0'],
                ['q', 'w', 'e', 'r', 't', 'y', 'u', 'i', 'o', 'p'],
                ['a', 's', 'd', 'f', 'g', 'h', 'j', 'k', 'l', ';'],
                ['z', 'x', 'c', 'v', 'b', 'n', 'm', ',', '.', '/'],
                ['SHIFT', 'SPACE', 'BACKSPACE', 'ENTER']
            ],
            'uppercase': [
                ['!', '@', '#', '$', '%', '^', '&', '*', '(', ')'],
                ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P'],
                ['A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L', ':'],
                ['Z', 'X', 'C', 'V', 'B', 'N', 'M', '<', '>', '?'],
                ['SHIFT', 'SPACE', 'BACKSPACE', 'ENTER']
            ]
        }
        
        # Key dimensions
        self.key_width = 50
        self.key_height = 50
        self.key_gap = 5
        
        # Keyboard position (bottom of screen)
        self.keyboard_x = 50
        self.keyboard_y = 50
        
        # Selection state
        self.hovered_key = None
        self.hover_start_time = None
        self.hover_threshold = 0.5  # Seconds to hover for selection
        
        # Typing state
        self.typed_text = ""
        self.last_key_time = 0
        self.key_cooldown = 0.3  # Seconds between key presses
        
        # Visual feedback
        self.last_typed_key = None
        self.last_typed_time = 0
        
        # Colors
        self.bg_color = (40, 40, 40)
        self.key_color = (70, 70, 70)
        self.key_hover_color = (100, 150, 255)
        self.key_pressed_color = (0, 255, 0)
        self.text_color = (255, 255, 255)
        self.special_key_color = (90, 90, 120)
        
    def draw_keyboard(self, frame):
        """
        Draw the virtual keyboard on frame
        
        Args:
            frame: Frame to draw on
            
        Returns:
            dict: Key positions for hit detection
        """
        layout = self.layouts[self.current_layout]
        key_positions = {}
        
        # Create semi-transparent overlay
        overlay = frame.copy()
        height, width = frame.shape[:2]
        
        # Calculate keyboard dimensions
        max_keys_in_row = max(len(row) for row in layout)
        keyboard_width = max_keys_in_row * (self.key_width + self.key_gap)
        keyboard_height = len(layout) * (self.key_height + self.key_gap)
        
        # Center keyboard at bottom of screen
        self.keyboard_x = (width - keyboard_width) // 2
        self.keyboard_y = height - keyboard_height - 100
        
        # Draw background
        cv2.rectangle(overlay,
                     (self.keyboard_x - 10, self.keyboard_y - 10),
                     (self.keyboard_x + keyboard_width + 10, 
                      self.keyboard_y + keyboard_height + 60),
                     self.bg_color, -1)
        
        # Draw keys
        y_offset = self.keyboard_y
        
        for row_idx, row in enumerate(layout):
            # Calculate x offset to center this row
            row_width = len(row) * (self.key_width + self.key_gap)
            x_offset = self.keyboard_x + (keyboard_width - row_width) // 2
            
            for col_idx, key in enumerate(row):
                # Determine key width (special keys are wider)
                if key in ['SPACE', 'BACKSPACE', 'ENTER']:
                    key_w = self.key_width * 2
                elif key == 'SHIFT':
                    key_w = self.key_width * 1.5
                else:
                    key_w = self.key_width
                
                # Key position
                key_x = x_offset
                key_y = y_offset
                
                # Store position for hit detection
                key_positions[key] = {
                    'x1': key_x,
                    'y1': key_y,
                    'x2': key_x + int(key_w),
                    'y2': key_y + self.key_height,
                    'center': (key_x + int(key_w // 2), key_y + self.key_height // 2)
                }
                
                # Determine key color
                if self.hovered_key == key:
                    # Show hover progress
                    if self.hover_start_time:
                        elapsed = time.time() - self.hover_start_time
                        progress = min(elapsed / self.hover_threshold, 1.0)
                        
                        # Interpolate color based on progress
                        if progress >= 1.0:
                            color = self.key_pressed_color
                        else:
                            r = int(self.key_hover_color[0] + 
                                   (self.key_pressed_color[0] - self.key_hover_color[0]) * progress)
                            g = int(self.key_hover_color[1] + 
                                   (self.key_pressed_color[1] - self.key_hover_color[1]) * progress)
                            b = int(self.key_hover_color[2] + 
                                   (self.key_pressed_color[2] - self.key_hover_color[2]) * progress)
                            color = (r, g, b)
                    else:
                        color = self.key_hover_color
                elif key in ['SHIFT', 'BACKSPACE', 'ENTER']:
                    color = self.special_key_color
                else:
                    color = self.key_color
                
                # Draw key
                cv2.rectangle(overlay,
                            (key_x, key_y),
                            (key_x + int(key_w), key_y + self.key_height),
                            color, -1)
                
                # Draw key border
                cv2.rectangle(overlay,
                            (key_x, key_y),
                            (key_x + int(key_w), key_y + self.key_height),
                            (100, 100, 100), 2)
                
                # Draw key label
                font_scale = 0.4 if len(key) > 1 else 0.7
                text_size = cv2.getTextSize(key, cv2.FONT_HERSHEY_SIMPLEX, 
                                           font_scale, 2)[0]
                text_x = key_x + (int(key_w) - text_size[0]) // 2
                text_y = key_y + (self.key_height + text_size[1]) // 2
                
                cv2.putText(overlay, key, (text_x, text_y),
                           cv2.FONT_HERSHEY_SIMPLEX, font_scale, 
                           self.text_color, 2)
                
                # Draw hover progress bar
                if self.hovered_key == key and self.hover_start_time:
                    elapsed = time.time() - self.hover_start_time
                    progress = min(elapsed / self.hover_threshold, 1.0)
                    bar_width = int(key_w * progress)
                    
                    cv2.rectangle(overlay,
                                (key_x, key_y + self.key_height - 5),
                                (key_x + bar_width, key_y + self.key_height),
                                (0, 255, 0), -1)
                
                x_offset += int(key_w) + self.key_gap
            
            y_offset += self.key_height + self.key_gap
        
        # Draw typed text display
        text_display_y = self.keyboard_y - 40
        cv2.rectangle(overlay,
                     (self.keyboard_x, text_display_y - 30),
                     (self.keyboard_x + keyboard_width, text_display_y),
                     (60, 60, 60), -1)
        
        # Display text (last 40 characters)
        display_text = self.typed_text[-40:] if len(self.typed_text) > 40 else self.typed_text
        cv2.putText(overlay, display_text, 
                   (self.keyboard_x + 10, text_display_y - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, self.text_color, 1)
        
        # Blend overlay with original frame
        cv2.addWeighted(overlay, 0.9, frame, 0.1, 0, frame)
        
        return key_positions
    
    def check_finger_hover(self, finger_pos, key_positions):
        """
        Check if finger is hovering over a key
        
        Args:
            finger_pos: (x, y) position of finger
            key_positions: Dictionary of key positions
            
        Returns:
            str: Key being hovered or None
        """
        if not finger_pos:
            self.hovered_key = None
            self.hover_start_time = None
            return None
        
        x, y = finger_pos
        
        # Check each key
        for key, pos in key_positions.items():
            if (pos['x1'] <= x <= pos['x2'] and 
                pos['y1'] <= y <= pos['y2']):
                
                # New key hovered
                if self.hovered_key != key:
                    self.hovered_key = key
                    self.hover_start_time = time.time()
                
                # Check if hover duration exceeded
                if self.hover_start_time:
                    elapsed = time.time() - self.hover_start_time
                    if elapsed >= self.hover_threshold:
                        # Key selected!
                        self._process_key_press(key)
                        self.hover_start_time = None  # Reset
                        return key
                
                return key
        
        # No key hovered
        if self.hovered_key:
            self.hovered_key = None
            self.hover_start_time = None
        
        return None
    
    def process_pinch(self, hands_data, key_positions):
        """
        Process pinch gesture to select key under pinch
        
        Args:
            hands_data: Hand tracking results
            key_positions: Dictionary of key positions
            
        Returns:
            str: Key pressed or None
        """
        if not hands_data:
            return None
        
        for hand in hands_data:
            if hand['gesture'] == 'PINCH':
                # Get pinch position (between thumb and index)
                thumb_pos = hand['finger_tips']['thumb']
                index_pos = hand['finger_tips']['index']
                pinch_pos = (
                    (thumb_pos[0] + index_pos[0]) // 2,
                    (thumb_pos[1] + index_pos[1]) // 2
                )
                
                # Check if pinching over a key
                for key, pos in key_positions.items():
                    if (pos['x1'] <= pinch_pos[0] <= pos['x2'] and 
                        pos['y1'] <= pinch_pos[1] <= pos['y2']):
                        
                        # Check cooldown
                        if time.time() - self.last_key_time >= self.key_cooldown:
                            self._process_key_press(key)
                            return key
        
        return None
    
    def _process_key_press(self, key):
        """
        Process a key press
        
        Args:
            key: Key that was pressed
        """
        current_time = time.time()
        
        # Check cooldown
        if current_time - self.last_key_time < self.key_cooldown:
            return
        
        self.last_key_time = current_time
        self.last_typed_key = key
        self.last_typed_time = current_time
        
        # Process special keys
        if key == 'SPACE':
            self.typed_text += ' '
            pyautogui.press('space')
        elif key == 'BACKSPACE':
            if self.typed_text:
                self.typed_text = self.typed_text[:-1]
            pyautogui.press('backspace')
        elif key == 'ENTER':
            self.typed_text += '\\n'
            pyautogui.press('enter')
        elif key == 'SHIFT':
            # Toggle layout
            if self.current_layout == 'lowercase':
                self.current_layout = 'uppercase'
            else:
                self.current_layout = 'lowercase'
        else:
            # Regular key
            self.typed_text += key
            pyautogui.press(key)
    
    def clear_text(self):
        """Clear the typed text"""
        self.typed_text = ""
    
    def get_typed_text(self):
        """Get the current typed text"""
        return self.typed_text
    
    def draw_hand_pointer(self, frame, hands_data):
        """
        Draw visual pointer for hand position
        
        Args:
            frame: Frame to draw on
            hands_data: Hand tracking results
        """
        if not hands_data:
            return
        
        for hand in hands_data:
            # Get index finger tip
            index_pos = hand['finger_tips']['index']
            
            # Draw pointer circle
            cv2.circle(frame, index_pos, 15, (0, 255, 255), 3)
            cv2.circle(frame, index_pos, 5, (0, 255, 255), -1)
            
            # Draw hand label
            cv2.putText(frame, f"{hand['hand']} Hand",
                       (index_pos[0] + 20, index_pos[1] - 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)
