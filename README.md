# Eye Gesture Laptop Control

A real-time laptop control system that uses eye tracking and gesture detection through a webcam. Control your laptop with eye movements and blinks - perfect for hands-free operation!

## Features

- **Real-time Eye Tracking**: Uses MediaPipe Face Landmarker for accurate eye detection
- **Multiple Control Modes**: Switch between different modes for different applications
- **Gesture Recognition**: Detects eye movements (left, right, up, down) and blinks
- **Hands-Free Control**: Perfect for presentations, video watching, or accessibility
- **Visual Feedback**: Live webcam feed with eye landmarks and gesture indicators
- **Optimized Performance**: Designed for laptops with efficient resource usage

## Control Modes

### 1. General Mode (Default)
- **Double Blink**: Mouse Click
- **Look Left**: Back (Alt+Left)
- **Look Right**: Forward (Alt+Right)
- **Look Up/Down**: Scroll

### 2. Browser Mode
- **Double Blink**: New Tab (Ctrl+T)
- **Look Left**: Previous Tab (Ctrl+Shift+Tab)
- **Look Right**: Next Tab (Ctrl+Tab)
- **Look Up/Down**: Scroll

### 3. Video Player Mode
- **Double Blink**: Play/Pause (Space)
- **Look Left**: Rewind 5 seconds
- **Look Right**: Forward 5 seconds
- **Look Up/Down**: Scroll

### 4. Presentation Mode
- **Double Blink**: Start Slideshow (F5)
- **Look Left**: Previous Slide
- **Look Right**: Next Slide
- **Look Up/Down**: Scroll

### 5. Mouse Control Mode
- **Double Blink**: Click
- **Look Left**: Move cursor left
- **Look Right**: Move cursor right
- **Look Up**: Move cursor up
- **Look Down**: Move cursor down

## Requirements

- Python 3.8 or higher
- Webcam
- Windows/Linux/Mac OS

## Installation

1. **Clone or download this repository**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify installation**:
   ```bash
   python -c "import cv2, mediapipe, pyautogui; print('All dependencies installed successfully!')"
   ```

## Usage

1. **Run the application**:
   ```bash
   python main.py
   ```

2. **Calibration Phase**:
   - When the application starts, it will calibrate for a few seconds
   - Look straight ahead at the camera during calibration
   - Wait for "Active" status to appear

3. **Choose Your Mode**:
   - Press **'M'** to cycle through different control modes
   - Each mode is optimized for specific tasks
   - The current mode and its controls are displayed on screen

4. **Control Your Laptop**:
   - Perform gestures to control your laptop
   - Hold gaze for 1 second to trigger action
   - Visual feedback shows detected gestures and actions

5. **Keyboard Shortcuts**:
   - **'M'**: Cycle through control modes
   - **'Q'**: Quit the application
   - **'S'**: Toggle eye landmarks display
   - **'D'**: Toggle debug metrics display

## Practical Use Cases

### Watching Videos/Movies
1. Switch to **Video Mode** (press 'M')
2. Double blink to play/pause
3. Look left/right to skip backward/forward
4. Look up/down to scroll through video list

### Web Browsing
1. Switch to **Browser Mode**
2. Look left/right to switch between tabs
3. Double blink to open new tab
4. Look up/down to scroll pages

### Presentations
1. Switch to **Presentation Mode**
2. Double blink to start slideshow
3. Look left/right to navigate slides
4. Hands-free presenting!

### Mouse Control
1. Switch to **Mouse Mode**
2. Look in any direction to move cursor
3. Double blink to click
4. Perfect for accessibility needs

## Project Structure

```
AI EYE GESTURE/
│
├── main.py                    # Main application entry point
├── eye_tracker.py             # Eye tracking and landmark detection
├── gesture_detector.py        # Gesture recognition logic
├── laptop_controller.py       # Laptop-specific control modes and actions
├── controller.py              # Basic system control (legacy)
├── face_landmarker.task       # MediaPipe model file
├── requirements.txt           # Python dependencies
└── README.md                  # Documentation
```

## Module Overview

### eye_tracker.py
- Initializes MediaPipe Face Landmarker
- Detects facial landmarks in real-time
- Calculates Eye Aspect Ratio (EAR) for blink detection
- Computes gaze ratios for direction detection
- Optimized for laptop webcams

### gesture_detector.py
- Detects single and double blinks
- Recognizes gaze directions (left, right, up, down)
- Implements gesture filtering and stability checks
- Auto-calibration for vertical gaze detection
- Reduces false positives with longer hold times

### laptop_controller.py
- **5 specialized control modes** for different use cases
- Maps gestures to application-specific actions
- Prevents accidental triggers with smart cooldowns
- Mode-specific keyboard shortcuts and hotkeys
- Mouse cursor control in Mouse Mode

### main.py
- Integrates all modules
- Manages webcam capture
- Renders UI with mode indicators and controls
- Handles the main application loop
- Provides real-time visual feedback

## How It Works

1. **Eye Tracking**: MediaPipe Face Mesh detects 468 facial landmarks in real-time, focusing on eye regions and iris positions.

2. **Blink Detection**: Calculates Eye Aspect Ratio (EAR) - the ratio between eye height and width. When EAR drops below a threshold, a blink is detected. Two blinks within 0.5 seconds = double blink.

3. **Gaze Detection**: 
   - Horizontal gaze: Measures iris position relative to eye corners
   - Vertical gaze: Compares current EAR to calibrated baseline
   - Requires stable gaze for multiple frames to trigger action

4. **Action Execution**: Gestures are mapped to PyAutoGUI commands with cooldown periods to prevent accidental repeated triggers.

## Customization

You can adjust various parameters in the code:

### In gesture_detector.py:
- `EAR_THRESHOLD`: Blink sensitivity (default: 0.16)
- `GAZE_LEFT_THRESHOLD` / `GAZE_RIGHT_THRESHOLD`: Horizontal gaze sensitivity (default: 0.40/0.60)
- `GAZE_VERTICAL_THRESHOLD`: Vertical gaze sensitivity (default: 0.06)
- `double_blink_window`: Time window for double blink (default: 0.6s)
- `GAZE_STABLE_THRESHOLD`: Frames for stable gaze (default: 5)

### In laptop_controller.py:
- `action_cooldown`: Minimum time between actions (default: 0.5s)
- `gaze_hold_threshold`: Time to hold gaze before action (default: 1.0s)
- `mouse_speed`: Cursor movement speed in Mouse Mode (default: 15 pixels)
- `scroll_amount`: Scroll speed (default: 2)

### Adding Custom Modes:
You can easily add your own control modes by:
1. Adding a new mode to `MODES` dictionary in `laptop_controller.py`
2. Creating action methods for that mode
3. Adding the mode to the gesture processing logic

## Troubleshooting

### Actions triggering too frequently
- Increase `action_cooldown` in `laptop_controller.py` (line 27)
- Increase `gaze_hold_threshold` for longer hold requirement
- Increase `GAZE_STABLE_THRESHOLD` in `gesture_detector.py`

### Actions not triggering
- Decrease `gaze_hold_threshold` for faster response
- Adjust `GAZE_LEFT_THRESHOLD` and `GAZE_RIGHT_THRESHOLD` if horizontal gaze not detected
- Ensure good lighting on your face
- Reduce `GAZE_STABLE_THRESHOLD` if gestures require too much stability

### Double blink not working
- Blink more deliberately with clear eye closures
- Adjust `EAR_THRESHOLD` in `gesture_detector.py` (lower = more sensitive)
- Practice double blinking with visible metrics (press 'D')

### Webcam not detected
- Ensure webcam is not being used by another application
- Try changing camera index in `main.py`: `cv2.VideoCapture(0)` → `cv2.VideoCapture(1)`

### Poor detection accuracy on laptop
- Position laptop so camera is at eye level
- Ensure good front-facing lighting
- Sit 1-2 feet from the camera
- Minimize head movements
- Complete the calibration phase by looking straight ahead

### Performance issues on older laptops
- Close other applications to free up resources
- Reduce camera resolution in `main.py`
- Disable landmarks display (press 'S')
- Disable debug metrics (press 'D')

## Performance Tips for Laptops

1. **Optimal Positioning**:
   - Sit directly in front of the webcam
   - Maintain 1-2 feet distance
   - Keep your head relatively still

2. **Lighting**:
   - Face a light source (window or lamp)
   - Avoid backlighting
   - Even lighting on your face improves accuracy

3. **Calibration**:
   - Look straight at the camera during calibration
   - Don't move your head during calibration
   - Recalibrate if accuracy decreases (restart app)

4. **Battery Life**:
   - Expect ~10-15% higher battery usage
   - Use when plugged in for presentations
   - Close application when not needed

5. **Mode Selection**:
   - Use appropriate mode for your task
   - Video Mode for YouTube/Netflix
   - Browser Mode for web surfing
   - Mouse Mode for accessibility

## Safety Features

- **PyAutoGUI Failsafe**: Move mouse to screen corner to abort all actions
- **Action cooldowns**: Prevents accidental rapid triggering
- **Gesture stability**: Requires consistent detection before triggering
- **Calibration**: Personalizes detection to your eye characteristics

## Dependencies

- **OpenCV (cv2)**: Video capture and image processing
- **MediaPipe**: Face mesh and landmark detection
- **PyAutoGUI**: System control (mouse, keyboard, scrolling)
- **NumPy**: Numerical calculations

## Performance Tips

1. Use adequate lighting for better face detection
2. Maintain consistent distance from camera
3. Minimize head movements for better tracking
4. Close unnecessary applications for better performance
5. Use a decent webcam (720p or higher recommended)

## Limitations

- Requires clear view of face and eyes
- Performance depends on laptop hardware and webcam quality
- May not work well with certain glasses (though often works)
- Requires calibration for each session
- Not suitable for very low light conditions
- Battery consumption increases during use
- Works best with external webcam on older laptops

## Future Enhancements

Possible improvements:
- Voice command integration for mode switching
- Profile saving for personalized settings
- Multi-user support with face recognition
- Mobile app remote control
- Custom gesture recording
- Application auto-detection (auto-switch to video mode when YouTube opens)
- Accessibility enhancements
- Gesture macros for complex actions

## Accessibility

This tool can be invaluable for users with limited hand mobility:
- Hands-free computer control
- Mouse cursor navigation
- Application switching
- Media playback control
- Web browsing

**Note**: For serious accessibility use, consider:
- External webcam for better angle
- Good lighting setup
- Comfortable seating position
- Regular breaks to avoid eye strain

## Tips for Best Experience

### For Video Watching:
1. Start video normally
2. Switch to Video Mode (M key)
3. Use double blink for play/pause
4. Look left/right to skip scenes
5. Position yourself comfortably

### For Presentations:
1. Start in Presentation Mode
2. Double blink to begin slideshow
3. Look right to advance slides
4. Look left to go back
5. Hands-free presenting!

### For Browsing:
1. Use Browser Mode
2. Look left/right to switch tabs
3. Double blink for new tab
4. Use Mouse Mode when needed to click links

### For Work:
1. General Mode for navigation
2. Alt+Tab still works for app switching
3. Use mode switching strategically
4. Combine with regular controls

## License

This project is provided as-is for educational, personal, and accessibility use.

## Contributing

Feel free to fork, modify, and submit pull requests. Suggestions and improvements are welcome!

Ideas for contribution:
- Add new control modes
- Improve gesture detection accuracy
- Optimize for different webcam types
- Add support for more applications
- Improve documentation

## Acknowledgments

- MediaPipe by Google for face landmark technology
- OpenCV community for computer vision tools
- PyAutoGUI for cross-platform automation
- All contributors and testers

---

**Important Notes**:
- This is assistive/accessibility technology - use responsibly
- Be aware of privacy when using webcam-based applications
- Take regular breaks to avoid eye strain
- Not intended to replace traditional input methods entirely
- Best used as a supplementary control method

**Support**: For issues, suggestions, or questions, please open an issue on the repository.

Enjoy hands-free laptop control with your eyes! 👁️💻
