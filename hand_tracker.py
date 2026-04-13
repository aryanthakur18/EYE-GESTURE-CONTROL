"""
Hand Tracker Module
Detects hand gestures and finger positions for typing and control
REQUIRES: MediaPipe < 0.10 with solutions API
Note: Hand tracking is OPTIONAL - app works without it
"""

import cv2
import numpy as np
import time

# Try to import MediaPipe solutions - it's optional
try:
    from mediapipe import solutions
    import mediapipe as mp
    HAND_TRACKING_AVAILABLE = True
except (ImportError, AttributeError):
    HAND_TRACKING_AVAILABLE = False
    print("Note: Hand tracking not available (requires MediaPipe < 0.10)")
    print("Eye control features will work normally.")


class HandTracker:
    """
    Tracks hands and finger positions using MediaPipe Hands
    """
    
    def __init__(self):
        """Initialize hand tracking with MediaPipe solutions"""
        
        if not HAND_TRACKING_AVAILABLE:
            print("Hand tracking disabled - MediaPipe solutions not available")
            self.hands = None
            return
        
        # Initialize MediaPipe Hands
        try:
            self.mp_hands = solutions.hands
            self.hands = self.mp_hands.Hands(
                static_image_mode=False,
                max_num_hands=2,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )
            self.mp_drawing = solutions.drawing_utils
            self.mp_drawing_styles = solutions.drawing_styles
            print("✓ Hand tracking initialized successfully!")
        except Exception as e:
            print(f"✗ Could not initialize hand tracking: {e}")
            print("  Eye control will work normally")
            self.hands = None
            return
        
        # Hand landmarks indices
        self.THUMB_TIP = 4
        self.INDEX_TIP = 8
        self.MIDDLE_TIP = 12
        self.RING_TIP = 16
        self.PINKY_TIP = 20
        
        # Finger names
        self.finger_names = ['Thumb', 'Index', 'Middle', 'Ring', 'Pinky']
        
        # Gesture state
        self.current_gesture = None
        self.last_gesture_time = 0
        self.gesture_cooldown = 0.3  # Seconds between gestures
        
        # Finger tracking for typing
        self.finger_positions = {}
        self.active_hand = None  # 'Left' or 'Right'
        
        # Pinch detection threshold
        self.pinch_threshold = 50  # Pixels
        
        # Performance
        self.process_every_n_frames = 1  # Process every frame for responsiveness
        self.frame_count = 0
        
    def process_frame(self, frame):
        """
        Process video frame and detect hands
        
        Args:
            frame: Input BGR frame
            
        Returns:
            list: Hand tracking results with landmarks and gestures
        """
        if not self.hands:
            return None
            
        self.frame_count += 1
        
        # Skip frames for performance if needed
        if self.frame_count % self.process_every_n_frames != 0:
            return None
        
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process the frame
        results = self.hands.process(rgb_frame)
        
        if not results.multi_hand_landmarks:
            return None
        
        # Extract hand information
        hands_data = []
        
        for hand_idx, hand_landmarks in enumerate(results.multi_hand_landmarks):
            # Get handedness (left or right)
            hand_label = results.multi_handedness[hand_idx].classification[0].label
            
            # Get landmarks as list
            landmarks = []
            for lm in hand_landmarks.landmark:
                landmarks.append({
                    'x': lm.x,
                    'y': lm.y,
                    'z': lm.z
                })
            
            # Detect gestures
            gesture = self._detect_hand_gesture(landmarks, frame.shape)
            
            # Get finger positions
            finger_tips = self._get_finger_tips(landmarks, frame.shape)
            
            hands_data.append({
                'hand': hand_label,
                'landmarks': landmarks,
                'gesture': gesture,
                'finger_tips': finger_tips,
                'raw_landmarks': hand_landmarks
            })
        
        return hands_data
    
    def _get_finger_tips(self, landmarks, frame_shape):
        """
        Get positions of all finger tips
        
        Args:
            landmarks: Hand landmarks
            frame_shape: Frame dimensions
            
        Returns:
            dict: Finger tip positions
        """
        height, width = frame_shape[:2]
        
        tips = {
            'thumb': (int(landmarks[self.THUMB_TIP]['x'] * width),
                     int(landmarks[self.THUMB_TIP]['y'] * height)),
            'index': (int(landmarks[self.INDEX_TIP]['x'] * width),
                     int(landmarks[self.INDEX_TIP]['y'] * height)),
            'middle': (int(landmarks[self.MIDDLE_TIP]['x'] * width),
                      int(landmarks[self.MIDDLE_TIP]['y'] * height)),
            'ring': (int(landmarks[self.RING_TIP]['x'] * width),
                    int(landmarks[self.RING_TIP]['y'] * height)),
            'pinky': (int(landmarks[self.PINKY_TIP]['x'] * width),
                     int(landmarks[self.PINKY_TIP]['y'] * height))
        }
        
        return tips
    
    def _detect_hand_gesture(self, landmarks, frame_shape):
        """
        Detect hand gestures based on finger positions
        
        Args:
            landmarks: Hand landmarks
            frame_shape: Frame dimensions
            
        Returns:
            str: Detected gesture name
        """
        # Get which fingers are extended
        fingers_up = self._count_fingers(landmarks)
        
        # Check for specific gestures
        if fingers_up == [0, 0, 0, 0, 0]:
            return 'FIST'
        elif fingers_up == [1, 1, 1, 1, 1]:
            return 'OPEN_HAND'
        elif fingers_up == [0, 1, 0, 0, 0]:
            return 'POINTING'  # Index finger only
        elif fingers_up == [0, 1, 1, 0, 0]:
            return 'PEACE'  # Index and middle
        elif fingers_up == [1, 1, 0, 0, 0]:
            return 'PINCH_READY'  # Thumb and index
        elif fingers_up == [1, 0, 0, 0, 0]:
            return 'THUMBS_UP'
        elif fingers_up == [0, 0, 0, 0, 1]:
            return 'PINKY_UP'
        
        # Check for pinch gesture (thumb and index close together)
        if self._is_pinching(landmarks, frame_shape):
            return 'PINCH'
        
        return 'UNKNOWN'
    
    def _count_fingers(self, landmarks):
        """
        Count which fingers are extended
        
        Args:
            landmarks: Hand landmarks
            
        Returns:
            list: Boolean list [thumb, index, middle, ring, pinky]
        """
        fingers = []
        
        # Thumb - check if tip is to the right/left of IP joint
        if landmarks[self.THUMB_TIP]['x'] < landmarks[3]['x']:  # Right hand
            fingers.append(1)
        else:
            fingers.append(0)
        
        # Other fingers - check if tip is above PIP joint
        finger_tips = [8, 12, 16, 20]
        finger_pips = [6, 10, 14, 18]
        
        for tip, pip in zip(finger_tips, finger_pips):
            if landmarks[tip]['y'] < landmarks[pip]['y']:
                fingers.append(1)
            else:
                fingers.append(0)
        
        return fingers
    
    def _is_pinching(self, landmarks, frame_shape):
        """
        Check if thumb and index finger are pinching
        
        Args:
            landmarks: Hand landmarks
            frame_shape: Frame dimensions
            
        Returns:
            bool: True if pinching
        """
        height, width = frame_shape[:2]
        
        # Get thumb tip and index tip positions
        thumb_x = landmarks[self.THUMB_TIP]['x'] * width
        thumb_y = landmarks[self.THUMB_TIP]['y'] * height
        index_x = landmarks[self.INDEX_TIP]['x'] * width
        index_y = landmarks[self.INDEX_TIP]['y'] * height
        
        # Calculate distance
        distance = np.sqrt((thumb_x - index_x)**2 + (thumb_y - index_y)**2)
        
        return distance < self.pinch_threshold
    
    def get_pointing_finger_position(self, hands_data):
        """
        Get the position of pointing finger (index finger tip)
        
        Args:
            hands_data: Hand tracking results
            
        Returns:
            tuple: (x, y) position or None
        """
        if not hands_data:
            return None
        
        # Get first detected hand
        hand = hands_data[0]
        
        if hand['gesture'] == 'POINTING':
            return hand['finger_tips']['index']
        
        return None
    
    def draw_landmarks(self, frame, hands_data):
        """
        Draw hand landmarks on frame
        
        Args:
            frame: Frame to draw on
            hands_data: Hand tracking results
        """
        if not hands_data or not self.hands:
            return
        
        for hand in hands_data:
            # Draw landmarks and connections
            self.mp_drawing.draw_landmarks(
                frame,
                hand['raw_landmarks'],
                self.mp_hands.HAND_CONNECTIONS,
                self.mp_drawing_styles.get_default_hand_landmarks_style(),
                self.mp_drawing_styles.get_default_hand_connections_style()
            )
            
            # Draw gesture label  
            finger_tips = hand['finger_tips']
            index_pos = finger_tips['index']
            
            # Put gesture text above index finger
            cv2.putText(frame, hand['gesture'], 
                       (index_pos[0] - 30, index_pos[1] - 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
            # Draw circles on finger tips
            for finger, pos in finger_tips.items():
                cv2.circle(frame, pos, 8, (255, 0, 255), -1)
    
    def cleanup(self):
        """Release resources"""
        if self.hands:
            self.hands.close()
