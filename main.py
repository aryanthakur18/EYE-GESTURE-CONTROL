"""
Eye Gesture Control System
Main application that integrates eye tracking, gesture detection, and system control
"""

import cv2
import sys
import time
from eye_tracker import EyeTracker
from gesture_detector import GestureDetector
from laptop_controller import LaptopController
from mouse_controller import EyeMouseController
from universal_controller import UniversalController
from ui_overlay import UIOverlay
from hand_tracker import HandTracker
from virtual_keyboard import VirtualKeyboard


class EyeGestureApp:
    """
    Main application class for eye gesture control
    """
    
    def __init__(self):
        """Initialize the eye gesture control application"""
        print("Initializing Eye Gesture Control System...")
        
        # Initialize modules
        self.eye_tracker = EyeTracker()
        self.gesture_detector = GestureDetector()
        self.controller = LaptopController()
        self.mouse_controller = EyeMouseController()
        self.universal_controller = UniversalController()
        self.ui_overlay = UIOverlay()
        
        # Hand tracking and virtual keyboard (optional)
        self.hand_tracker = HandTracker()
        self.hand_tracking_enabled = self.hand_tracker.hands is not None
        
        if self.hand_tracking_enabled:
            self.virtual_keyboard = VirtualKeyboard()
            print("✓ Hand typing feature enabled! Press K to activate")
        else:
            self.virtual_keyboard = None
            print("ℹ Hand typing not available (requires MediaPipe < 0.10)")
        
        self.typing_mode = False  # Toggle for typing mode
        
        # Control mode (laptop, mouse, universal, or typing)
        self.control_mode = 'UNIVERSAL'  # 'LAPTOP', 'MOUSE', 'UNIVERSAL', or 'TYPING'
        
        # Video capture settings
        self.cap = None
        self.frame_width = 640
        self.frame_height = 480
        self.fps = 30
        
        # UI settings
        self.show_landmarks = True
        self.show_metrics = True
        
        # Performance tracking
        self.frame_count = 0
        self.start_time = time.time()
        self.current_fps = 0
        
        print("Initialization complete!")
    
    def initialize_camera(self):
        """
        Initialize webcam capture
        
        Returns:
            bool: True if successful, False otherwise
        """
        print("Starting webcam...")
        self.cap = cv2.VideoCapture(0)
        
        if not self.cap.isOpened():
            print("Error: Could not open webcam")
            return False
        
        # Set camera properties for better performance
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.frame_width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.frame_height)
        self.cap.set(cv2.CAP_PROP_FPS, self.fps)
        
        print("Webcam started successfully!")
        return True
    
    def draw_ui(self, frame, gaze_direction, left_ear, right_ear, calibration_progress):
        """
        Draw UI elements on the frame
        
        Args:
            frame: Video frame to draw on
            gaze_direction: Current gaze direction
            left_ear: Left eye aspect ratio
            right_ear: Right eye aspect ratio
            calibration_progress: Calibration progress percentage
        """
        height, width = frame.shape[:2]
        
        # Create semi-transparent overlay for UI
        overlay = frame.copy()
        
        # Draw header background (larger for mouse mode)
        header_height = 120 if self.control_mode == 'MOUSE' else 100
        cv2.rectangle(overlay, (0, 0), (width, header_height), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
        
        # Draw title based on control mode
        if self.control_mode == 'UNIVERSAL':
            title = "Universal Eye Controller"
            title_color = (0, 255, 150)
        elif self.control_mode == 'MOUSE':
            title = "Eye Mouse Pointer Control"
            title_color = (0, 255, 255)
        elif self.control_mode == 'TYPING':
            title = "Hand Gesture Typing"
            title_color = (255, 150, 0)
        else:
            title = "Eye Gesture Laptop Control"
            title_color = (0, 255, 255)
        
        cv2.putText(frame, title, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, title_color, 2)
        
        # Show control mode prominently
        if self.control_mode == 'UNIVERSAL':
            mode_text = f"Mode: UNIVERSAL | Context: {self.universal_controller.current_context}"
            mode_color = (0, 255, 150)
        elif self.control_mode == 'TYPING':
            mode_text = "Mode: HAND TYPING"
            mode_color = (255, 150, 0)
        else:
            mode_text = f"Mode: {'MOUSE POINTER' if self.control_mode == 'MOUSE' else 'LAPTOP APPS'}"
            mode_color = (255, 100, 255) if self.control_mode == 'MOUSE' else (0, 255, 0)
        cv2.putText(frame, mode_text, (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, mode_color, 2)
        
        # Show submode or mouse position
        if self.control_mode == 'UNIVERSAL':
            menu_status = "MENU OPEN" if self.ui_overlay.show_menu else "Quick Actions"
            cv2.putText(frame, f"Status: {menu_status}", (10, 90),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (100, 255, 200), 1)
        elif self.control_mode == 'TYPING':
            typed_preview = self.virtual_keyboard.get_typed_text()[-20:] if self.virtual_keyboard.get_typed_text() else "Ready to type..."
            cv2.putText(frame, f"Text: {typed_preview}", (10, 90),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 200, 100), 1)
        elif self.control_mode == 'MOUSE':
            mouse_info = self.mouse_controller.get_mouse_info()
            info_text = f"Position: ({mouse_info['x']}, {mouse_info['y']}) | Speed: {self.mouse_controller.move_speed}px"
            cv2.putText(frame, info_text, (10, 90),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 255), 1)
        else:
            submode_text = self.controller.MODES[self.controller.current_mode]
            cv2.putText(frame, f"App Mode: {submode_text}", (10, 90),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (100, 200, 100), 1)
        
        # Calibration status or quick help
        if calibration_progress < 100:
            status_text = f"Calibrating... {calibration_progress:.0f}%"
            color = (0, 165, 255)
            y_pos = header_height - 20
            cv2.putText(frame, status_text, (10, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        else:
            if self.control_mode == 'UNIVERSAL':
                help_text = "Double Blink = Open Menu | SPACE = Change Context | TAB = Switch Mode"
            elif self.control_mode == 'TYPING':
                help_text = "Point at keys or Pinch to type | K = Exit Typing Mode"
            elif self.control_mode == 'MOUSE':
                help_text = "Look = Move | Double Blink = Click | TAB = Switch Mode"
            else:
                help_text = "M = Change App Mode | TAB = Switch to Mouse"
            cv2.putText(frame, help_text, (10, header_height - 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.45, (150, 150, 150), 1)
        
        # Draw metrics if enabled
        if self.show_metrics:
            # Current gaze direction
            gaze_text = f"Gaze: {gaze_direction.upper()}"
            gaze_color = (255, 255, 0) if gaze_direction != "center" else (200, 200, 200)
            cv2.putText(frame, gaze_text, (10, height - 70),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, gaze_color, 2)
            
            # Eye aspect ratios
            ear_text = f"EAR: L={left_ear:.2f} R={right_ear:.2f}"
            cv2.putText(frame, ear_text, (10, height - 40),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
            
            # FPS
            fps_text = f"FPS: {self.current_fps:.1f}"
            cv2.putText(frame, fps_text, (10, height - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        
        # Show last action - get from appropriate controller
        if self.control_mode == 'UNIVERSAL':
            last_action = self.universal_controller.get_last_action(max_age=1.5)
        elif self.control_mode == 'TYPING':
            # Show last typed key
            if self.hand_tracking_enabled and self.virtual_keyboard and \
               self.virtual_keyboard.last_typed_key and \
               (time.time() - self.virtual_keyboard.last_typed_time < 1.0):
                last_action = f"Typed: {self.virtual_keyboard.last_typed_key}"
            else:
                last_action = "Hand typing not available" if not self.hand_tracking_enabled else None
        elif self.control_mode == 'MOUSE':
            last_action = self.mouse_controller.get_last_action(max_age=1.0)
        else:
            last_action = self.controller.get_last_action(max_age=1.5)
        
        if last_action:
            action_text = f"Action: {last_action}"
            # Draw action notification with background
            text_size = cv2.getTextSize(action_text, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)[0]
            action_x = width - text_size[0] - 20
            action_y = 50
            
            cv2.rectangle(frame, (action_x - 10, action_y - 30),
                         (action_x + text_size[0] + 10, action_y + 10),
                         (0, 0, 0), -1)
            action_color = (255, 100, 255) if self.control_mode == 'MOUSE' else (0, 255, 0)
            cv2.putText(frame, action_text, (action_x, action_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, action_color, 2)
        
        # Draw mode-specific guide
        if self.control_mode == 'UNIVERSAL':
            self._draw_universal_guide(frame)
            # Draw context menu if open
            if self.ui_overlay.show_menu:
                context_items = self.universal_controller.get_context_items()
                self.ui_overlay.show_context_menu(frame, context_items, 
                                                 self.universal_controller.current_context)
        elif self.control_mode == 'TYPING':
            self._draw_typing_guide(frame)
        elif self.control_mode == 'MOUSE':
            self._draw_mouse_guide(frame)
        else:
            self._draw_mode_guide(frame)
        
        # Draw gaze indicator
        self._draw_gaze_indicator(frame, gaze_direction)
    
    def _draw_mouse_guide(self, frame):
        """
        Draw mouse control guide
        
        Args:
            frame: Video frame to draw on
        """
        height, width = frame.shape[:2]
        
        # Position guide in bottom right
        guide_x = width - 280
        guide_y = height - 140
        
        # Draw semi-transparent background
        overlay = frame.copy()
        cv2.rectangle(overlay, (guide_x - 10, guide_y - 25),
                     (width - 10, height - 10), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        # Draw guide header
        cv2.putText(frame, "Mouse Pointer Controls:", (guide_x, guide_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 100, 255), 1)
        
        guides = [
            "Look Left = Move Cursor Left",
            "Look Right = Move Cursor Right",
            "Look Up = Move Cursor Up",
            "Look Down = Move Cursor Down",
            "Double Blink = Click",
            "+/- = Adjust Speed"
        ]
        
        y_offset = guide_y + 20
        for guide in guides:
            cv2.putText(frame, guide, (guide_x, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.35, (200, 200, 200), 1)
            y_offset += 18
    
    def _draw_mode_guide(self, frame):
        """
        Draw mode-specific gesture guide on the frame
        
        Args:
            frame: Video frame to draw on
        """
        height, width = frame.shape[:2]
        
        # Position guide in bottom right
        guide_x = width - 280
        guide_y = height - 160
        
        # Draw semi-transparent background
        overlay = frame.copy()
        cv2.rectangle(overlay, (guide_x - 10, guide_y - 25),
                     (width - 10, height - 10), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        # Draw guide header
        mode_name = self.controller.MODES[self.controller.current_mode]
        cv2.putText(frame, f"{mode_name} Controls:", (guide_x, guide_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
        
        # Get mode-specific controls
        controls = self.controller.get_mode_controls()
        
        guides = [
            f"Double Blink = {controls['blink']}",
            f"Look Left = {controls['left']}",
            f"Look Right = {controls['right']}",
            f"Look Up = {controls['up']}",
            f"Look Down = {controls['down']}"
        ]
        
        y_offset = guide_y + 20
        for guide in guides:
            cv2.putText(frame, guide, (guide_x, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.35, (200, 200, 200), 1)
            y_offset += 20
    
    def _draw_universal_guide(self, frame):
        """
        Draw universal controller guide
        
        Args:
            frame: Video frame to draw on
        """
        height, width = frame.shape[:2]
        
        # Position guide in bottom right
        guide_x = width - 280
        guide_y = height - 160
        
        # Draw semi-transparent background
        overlay = frame.copy()
        cv2.rectangle(overlay, (guide_x - 10, guide_y - 25),
                     (width - 10, height - 10), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        # Draw guide header
        context_name = self.universal_controller.current_context
        cv2.putText(frame, f"{context_name} Context:", (guide_x, guide_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 150), 1)
        
        # Context-specific guide
        guides = []
        if context_name == 'MOUSE':
            guides = ["Look = Move Cursor", "Double Blink = Click"]
        elif context_name == 'APPS':
            guides = ["Double Blink = Open Menu", "Look at app for 1.5s"]
        elif context_name == 'MEDIA':
            guides = ["Look Left = Previous", "Look Right = Next", "Blink = Play/Pause"]
        elif context_name == 'SYSTEM':
            guides = ["Look Up = Volume Up", "Look Down = Volume Down", "Blink = Menu"]
        else:
            guides = ["Double Blink = Open Menu", "Look to select"]
        
        guides.append("SPACE = Change Context")
        
        y_offset = guide_y + 20
        for guide in guides:
            cv2.putText(frame, guide, (guide_x, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.35, (200, 200, 200), 1)
            y_offset += 18
    
    def _draw_typing_guide(self, frame):
        """
        Draw typing mode guide
        
        Args:
            frame: Video frame to draw on
        """
        height, width = frame.shape[:2]
        
        # Position guide in bottom right
        guide_x = width - 280
        guide_y = height - 180
        
        # Draw semi-transparent background
        overlay = frame.copy()
        cv2.rectangle(overlay, (guide_x - 10, guide_y - 25),
                     (width - 10, height - 10), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        # Draw guide header
        cv2.putText(frame, "Hand Typing Controls:",  (guide_x, guide_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 150, 0), 1)
        
        guides = [
            "Method 1: POINTING",
            "  - Point at key",
            "  - Hold for 0.5s to type",
            "",
            "Method 2: PINCHING",
            "  - Pinch thumb + index",
            "  - Pinch over desired key",
            "",
            "Press K to exit"
        ]
        
        y_offset = guide_y + 20
        for guide in guides:
            cv2.putText(frame, guide, (guide_x, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.32, (200, 200, 200), 1)
            y_offset += 16
    
    def _draw_gaze_indicator(self, frame, gaze_direction):
        """
        Draw visual gaze direction indicator
        
        Args:
            frame: Video frame to draw on
            gaze_direction: Current gaze direction
        """
        height, width = frame.shape[:2]
        
        # Center position for indicator
        center_x = width // 2
        center_y = 120
        indicator_size = 30
        
        # Draw center circle
        cv2.circle(frame, (center_x, center_y), 5, (100, 100, 100), -1)
        
        # Draw direction indicator
        color = (0, 255, 0) if gaze_direction != "center" else (100, 100, 100)
        
        if gaze_direction == "left":
            end_point = (center_x - indicator_size, center_y)
        elif gaze_direction == "right":
            end_point = (center_x + indicator_size, center_y)
        elif gaze_direction == "up":
            end_point = (center_x, center_y - indicator_size)
        elif gaze_direction == "down":
            end_point = (center_x, center_y + indicator_size)
        else:
            end_point = (center_x, center_y)
        
        if gaze_direction != "center" and gaze_direction != "calibrating":
            cv2.arrowedLine(frame, (center_x, center_y), end_point, color, 3, tipLength=0.4)
    
    def update_fps(self):
        """Calculate and update FPS counter"""
        self.frame_count += 1
        elapsed_time = time.time() - self.start_time
        
        if elapsed_time > 1.0:  # Update every second
            self.current_fps = self.frame_count / elapsed_time
            self.frame_count = 0
            self.start_time = time.time()
    
    def _execute_universal_action(self, action_key):
        """
        Execute action from universal controller based on current context
        
        Args:
            action_key: Key identifying the selected action
        """
        context = self.universal_controller.current_context
        
        if context == 'APPS':
            self.universal_controller.launch_application(action_key)
        elif context == 'SYSTEM':
            self.universal_controller.execute_system_action(action_key)
        elif context == 'SMART_HOME':
            self.universal_controller.control_smart_device(action_key, 'toggle')
        elif context == 'MEDIA':
            self.universal_controller.execute_media_control(action_key)
        elif context == 'QUICK_ACTIONS':
            self.universal_controller.execute_quick_action(action_key)
    
    def _handle_media_gestures(self, gaze_direction, double_blink):
        """Handle media control gestures without menu"""
        if gaze_direction == 'RIGHT':
            self.universal_controller.execute_media_control('next')
        elif gaze_direction == 'LEFT':
            self.universal_controller.execute_media_control('previous')
        elif double_blink:
            self.universal_controller.execute_media_control('play_pause')
    
    def _handle_system_gestures(self, gaze_direction, double_blink):
        """Handle system control gestures without menu"""
        if gaze_direction == 'UP':
            self.universal_controller.execute_system_action('volume_up')
        elif gaze_direction == 'DOWN':
            self.universal_controller.execute_system_action('volume_down')
    
    def run(self):
        """
        Main application loop
        """
        if not self.initialize_camera():
            return
        
        print("\n" + "="*70)
        print("Eye Gesture Laptop Control Started!")
        print("="*70)
        print("\nCalibrating... Please look straight ahead for a few seconds.")
        print("\n" + "="*70)
        print("CONTROL MODES:")
        print("="*70)
        print("\n1. LAPTOP MODE (Default) - Application Controls:")
        print("   - General Mode: Back/Forward navigation")
        print("   - Browser Mode: Tab management")
        print("   - Video Mode: Media playback controls")
        print("   - Presentation Mode: Slide navigation")
        print("\n2. MOUSE MODE - Direct Pointer Control:")
        print("   - Look in any direction to move cursor")
        print("   - Double blink to click")
        print("   - Smooth, continuous mouse movement")
        print("\n" + "="*70)
        print("KEYBOARD SHORTCUTS:")
        print("="*70)
        print("  TAB : Switch between LAPTOP and MOUSE modes")
        print("  M   : Cycle through app modes (in LAPTOP mode)")
        print("  +/- : Increase/Decrease mouse speed (in MOUSE mode)")
        print("  Q   : Quit application")
        print("  S   : Toggle eye landmarks")
        print("  D   : Toggle debug metrics")
        print("="*70 + "\n")
        print("TIP: Start with LAPTOP mode, press TAB to switch to MOUSE mode!")
        print("="*70 + "\n")
        
        try:
            while True:
                # Capture frame
                ret, frame = self.cap.read()
                if not ret:
                    print("Error: Failed to capture frame")
                    break
                
                # Flip frame horizontally for mirror effect
                frame = cv2.flip(frame, 1)
                
                # Process hands for typing mode
                hands_data = None
                if self.control_mode == 'TYPING':
                    hands_data = self.hand_tracker.process_frame(frame)
                
                # Process frame with eye tracker
                results = self.eye_tracker.process_frame(frame)
                
                if results.face_landmarks:
                    # Get landmarks (first face)
                    landmarks = results.face_landmarks[0]
                    
                    # Calculate eye metrics
                    left_ear, right_ear = self.eye_tracker.get_eye_aspect_ratios(
                        landmarks, frame.shape
                    )
                    
                    # Get gaze ratios
                    left_gaze, right_gaze = self.eye_tracker.get_gaze_ratios(
                        landmarks, frame.shape
                    )
                    
                    # Detect blink
                    blink_detected = self.gesture_detector.detect_blink(left_ear, right_ear)
                    
                    # Detect double blink
                    double_blink = self.gesture_detector.detect_double_blink()
                    
                    # Detect gaze direction
                    gaze_direction = self.gesture_detector.detect_gaze_direction(
                        left_gaze, right_gaze, left_ear, right_ear
                    )
                    
                    # Process based on control mode
                    if self.control_mode == 'UNIVERSAL':
                        # Universal control with menu system
                        if self.ui_overlay.show_menu:
                            # Process menu selection
                            selected_key = self.ui_overlay.process_gaze_selection(gaze_direction)
                            if selected_key:
                                self._execute_universal_action(selected_key)
                                self.ui_overlay.show_menu = False
                        else:
                            # Quick actions without menu
                            if double_blink:
                                # Double blink opens menu in universal mode
                                self.ui_overlay.toggle_menu()
                            else:
                                # Direct context-based controls
                                context = self.universal_controller.current_context
                                if context == 'MOUSE':
                                    self.mouse_controller.process_gaze_for_mouse(
                                        gaze_direction, left_gaze, right_gaze,
                                        left_ear, right_ear, frame.shape
                                    )
                                elif context == 'MEDIA':
                                    self._handle_media_gestures(gaze_direction, double_blink)
                                elif context == 'SYSTEM':
                                    self._handle_system_gestures(gaze_direction, double_blink)
                    
                    elif self.control_mode == 'MOUSE':
                        # Mouse control mode - continuous pointer control
                        self.mouse_controller.process_gaze_for_mouse(
                            gaze_direction, left_gaze, right_gaze,
                            left_ear, right_ear, frame.shape
                        )
                        
                        # Double blink for click in mouse mode
                        if double_blink:
                            self.mouse_controller.click()
                    
                    elif self.control_mode == 'TYPING':
                        # Typing mode - hand gesture typing handled separately below
                        pass
                    
                    else:
                        # Laptop control mode - application controls
                        if double_blink:
                            self.controller.process_double_blink(True)
                        
                        # Process gaze for continuous actions
                        self.controller.process_gaze(gaze_direction)
                    
                    # Draw eye landmarks if enabled
                    if self.show_landmarks:
                        self.eye_tracker.draw_eye_landmarks(frame, landmarks, frame.shape)
                    
                    # Draw UI
                    calibration_progress = self.gesture_detector.get_calibration_progress()
                    self.draw_ui(frame, gaze_direction, left_ear, right_ear, calibration_progress)
                    
                else:
                    # No face detected
                    cv2.putText(frame, "No face detected", (10, 30),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                
                # Process hand typing mode (works with or without face detection)
                if self.control_mode == 'TYPING' and self.hand_tracking_enabled and self.virtual_keyboard:
                    if hands_data:
                        # Draw virtual keyboard
                        key_positions = self.virtual_keyboard.draw_keyboard(frame)
                        
                        # Draw hand landmarks
                        self.hand_tracker.draw_landmarks(frame, hands_data)
                        
                        # Draw hand pointer
                        self.virtual_keyboard.draw_hand_pointer(frame, hands_data)
                        
                        # Check for pinch to type (faster method)
                        pressed_key = self.virtual_keyboard.process_pinch(hands_data, key_positions)
                        
                        # Alternative: Check for hover to type (pointing method)
                        if not pressed_key:
                            pointing_pos = self.hand_tracker.get_pointing_finger_position(hands_data)
                            if pointing_pos:
                                self.virtual_keyboard.check_finger_hover(pointing_pos, key_positions)
                    else:
                        # Show message to user
                        cv2.putText(frame, "Place your hand in front of camera", 
                                   (frame.shape[1]//2 - 200, frame.shape[0]//2),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                        cv2.putText(frame, "Point or pinch to type!", 
                                   (frame.shape[1]//2 - 150, frame.shape[0]//2 + 40),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
                elif self.control_mode == 'TYPING' and not self.hand_tracking_enabled:
                    # Hand tracking not available
                    cv2.putText(frame, "Hand Typing Not Available", 
                               (frame.shape[1]//2 - 180, frame.shape[0]//2),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
                    cv2.putText(frame, "Requires MediaPipe < 0.10 with solutions API", 
                               (frame.shape[1]//2 - 250, frame.shape[0]//2 + 40),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100, 100, 255), 2)
                    cv2.putText(frame, "Press K or TAB to switch to eye control", 
                               (frame.shape[1]//2 - 220, frame.shape[0]//2 + 80),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)
                
                # Update FPS
                self.update_fps()
                
                # Display frame
                cv2.imshow('Eye Gesture Laptop Control', frame)
                
                # Handle key presses
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    print("\nShutting down...")
                    break
                elif key == ord('s'):
                    self.show_landmarks = not self.show_landmarks
                    print(f"Landmarks display: {'ON' if self.show_landmarks else 'OFF'}")
                elif key == ord('d'):
                    self.show_metrics = not self.show_metrics
                    print(f"Debug metrics: {'ON' if self.show_metrics else 'OFF'}")
                elif key == ord('m'):
                    if self.control_mode == 'LAPTOP':
                        self.controller.cycle_mode()
                    else:
                        self.mouse_controller.cycle_mouse_mode()
                elif key == 9:  # Tab key to cycle control mode
                    if self.hand_tracking_enabled:
                        modes = ['UNIVERSAL', 'MOUSE', 'LAPTOP', 'TYPING']
                    else:
                        modes = ['UNIVERSAL', 'MOUSE', 'LAPTOP']
                    current_idx = modes.index(self.control_mode) if self.control_mode in modes else 0
                    self.control_mode = modes[(current_idx + 1) % len(modes)]
                    mode_names = {
                        'UNIVERSAL': 'UNIVERSAL CONTROLLER',
                        'MOUSE': 'MOUSE POINTER CONTROL',
                        'LAPTOP': 'LAPTOP APPLICATION CONTROL',
                        'TYPING': 'HAND TYPING MODE'
                    }
                    print(f"\n{'='*60}")
                    print(f">>> Switched to {mode_names[self.control_mode]} <<<")
                    print(f"{'='*60}\n")
                elif key == ord('k'):  # K key to toggle typing mode directly
                    if not self.hand_tracking_enabled:
                        print("\n✗ Hand typing not available (MediaPipe version incompatible)")
                        print("  Eye control features work normally\n")
                    elif self.control_mode == 'TYPING':
                        self.control_mode = 'UNIVERSAL'
                        print("\n>>> Typing mode OFF <<<\n")
                    else:
                        self.control_mode = 'TYPING'
                        print("\n>>> Typing mode ON - Use your hands to type! <<<\n")
                elif key == ord(' '):  # Space key to cycle context in universal mode
                    if self.control_mode == 'UNIVERSAL':
                        self.universal_controller.cycle_context()
                        print(f"Context: {self.universal_controller.current_context}")
                elif key == ord('+') or key == ord('='):  # Increase speed
                    if self.control_mode == 'MOUSE':
                        self.mouse_controller.set_speed(self.mouse_controller.move_speed + 5)
                        print(f"Mouse speed: {self.mouse_controller.move_speed}")
                elif key == ord('-') or key == ord('_'):  # Decrease speed
                    if self.control_mode == 'MOUSE':
                        self.mouse_controller.set_speed(self.mouse_controller.move_speed - 5)
                        print(f"Mouse speed: {self.mouse_controller.move_speed}")
        
        except KeyboardInterrupt:
            print("\nInterrupted by user")
        
        except Exception as e:
            print(f"\nError occurred: {e}")
            import traceback
            traceback.print_exc()
        
        finally:
            # Cleanup
            self.cleanup()
    
    def cleanup(self):
        """Release resources and close windows"""
        print("Cleaning up resources...")
        
        if self.cap is not None:
            self.cap.release()
        
        self.eye_tracker.release()
        cv2.destroyAllWindows()
        
        print("Cleanup complete. Goodbye!")


def main():
    """Entry point of the application"""
    app = EyeGestureApp()
    app.run()


if __name__ == "__main__":
    main()
