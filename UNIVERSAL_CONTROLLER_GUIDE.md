# Universal Eye Controller Guide

## Overview
The Universal Eye Controller is a comprehensive eye-gesture control system that allows you to control your entire computer, launch applications, manage system settings, control media, and interface with smart home devices - all using just your eyes!

## Getting Started

### Running the Application
```bash
cd "d:\AI EYE GESTURE"
.venv\Scripts\python.exe main.py
```

### Application Modes
The application has **3 main modes**:
1. **UNIVERSAL** - Universal controller with menus and contexts
2. **MOUSE** - Direct mouse pointer control
3. **LAPTOP** - Application-specific keyboard shortcuts

Press **TAB** to cycle between modes.

---

## Universal Mode (Primary Focus)

### What is Universal Mode?
Universal mode provides a menu-based interface for controlling everything on your computer. It's organized into 6 contexts:

1. **APPS** - Launch applications
2. **SYSTEM** - System controls (volume, brightness, power)
3. **MOUSE** - Mouse cursor control
4. **MEDIA** - Media playback controls
5. **SMART_HOME** - Smart device control
6. **QUICK_ACTIONS** - Quick shortcuts

### Basic Controls
- **Double Blink**: Open/close context menu
- **SPACE**: Cycle through contexts
- **TAB**: Switch control mode
- **Q**: Quit application

### Using the Menu System

#### Step 1: Open Menu
1. Double blink to open the context menu
2. Menu items will appear on screen

#### Step 2: Select an Item
1. Look at the item you want to select
2. Hold your gaze for **1.5 seconds**
3. A progress bar will show selection progress
4. Item executes automatically when selection completes

#### Step 3: Close Menu
- Double blink again to close menu
- Or wait for auto-close after selection

---

## Contexts Explained

### 1. APPS Context
**Purpose**: Launch applications

**Available Apps**:
- Chrome
- Microsoft Edge
- VS Code
- Notepad
- Calculator
- File Explorer
- Spotify
- Discord

**How to Use**:
1. Press SPACE until you see "Context: APPS"
2. Double blink to open menu
3. Look at your desired app
4. Wait 1.5 seconds to launch

**Quick Actions** (without menu):
- None - use menu for app launching

---

### 2. SYSTEM Context
**Purpose**: Control system settings

**Available Actions**:
- Lock computer
- Sleep
- Shutdown
- Volume up/down
- Mute
- Brightness up/down
- Show desktop (Win+D)
- Task view (Win+Tab)
- Screenshot
- Start menu
- Notification center

**How to Use**:
1. Press SPACE until you see "Context: SYSTEM"
2. Double blink to open menu
3. Look at your desired action
4. Wait 1.5 seconds to execute

**Quick Actions** (without menu):
- Look UP = Volume up
- Look DOWN = Volume down

---

### 3. MOUSE Context
**Purpose**: Control mouse cursor

**Available Actions**:
- Direct mouse pointer control
- Click functionality

**How to Use**:
1. Press SPACE until you see "Context: MOUSE"
2. Direct control (no menu needed):
   - Look LEFT = Move cursor left
   - Look RIGHT = Move cursor right
   - Look UP = Move cursor up
   - Look DOWN = Move cursor down
   - Double Blink = Click

**Note**: For more advanced mouse control, switch to full MOUSE mode using TAB.

---

### 4. MEDIA Context
**Purpose**: Control media playback

**Available Actions**:
- Play/Pause
- Next track
- Previous track
- Volume up/down
- Mute
- Stop

**How to Use**:
1. Press SPACE until you see "Context: MEDIA"
2. Double blink to open menu OR use quick actions

**Quick Actions** (without menu):
- Look LEFT = Previous track
- Look RIGHT = Next track
- Double Blink = Play/Pause

---

### 5. SMART_HOME Context
**Purpose**: Control smart home devices

**Available Devices**:
- Living Room Light
- Bedroom Light
- Kitchen Light
- Thermostat
- Fan

**How to Use**:
1. Press SPACE until you see "Context: SMART_HOME"
2. Double blink to open menu
3. Look at device to control
4. Wait 1.5 seconds to toggle

**Note**: Currently a framework - requires API integration with your smart home system (Home Assistant, Google Home, Alexa, IFTTT, etc.)

---

### 6. QUICK_ACTIONS Context
**Purpose**: Quick shortcuts and clipboard actions

**Available Actions**:
- Copy
- Paste
- Undo
- Redo
- Select all
- New tab
- Close tab
- Find
- Save
- Refresh

**How to Use**:
1. Press SPACE until you see "Context: QUICK_ACTIONS"
2. Double blink to open menu
3. Look at your desired action
4. Wait 1.5 seconds to execute

---

## Other Control Modes

### Mouse Mode
Direct, continuous mouse pointer control.

**Keyboard Shortcut**: Press TAB to switch to mouse mode

**Controls**:
- Look in any direction to move cursor
- Double blink to click
- Press +/- to adjust speed
- Press M to change mouse mode (Directional/Gaze/Hybrid)

**Best For**: Precise cursor positioning, clicking buttons, using applications

---

### Laptop Mode
Application-specific keyboard shortcuts.

**Keyboard Shortcut**: Press TAB to switch to laptop mode

**Sub-modes** (Press M to cycle):
1. **GENERAL** - Basic navigation (Alt+Left/Right, Enter, Esc)
2. **BROWSER** - Web browsing (Ctrl+Tab, scroll, back/forward)
3. **VIDEO** - Video playback (Space, arrows, F, M)
4. **PRESENTATION** - PowerPoint control (F5, arrows, Esc)

**Best For**: Specific application tasks like browsing or watching videos

---

## Calibration

### First-Time Setup
1. Application auto-calibrates on startup
2. Look straight ahead for 30 frames (~1 second)
3. Calibration progress shows in header
4. Once 100%, all controls are active

### If Controls Feel Off
- Restart application for fresh calibration
- Ensure good lighting on your face
- Position camera at eye level
- Sit 50-70cm from camera

---

## Tips for Best Performance

### Eye Tracking
✅ **Good lighting** - Face should be well-lit
✅ **Steady position** - Minimize head movement
✅ **Clear view** - Remove glasses if tracking is poor
✅ **Blink naturally** - System filters out normal blinks

### Gesture Recognition
✅ **Deliberate movements** - Look clearly in each direction
✅ **Hold gaze** - Keep looking at target for full 1.5s
✅ **Double blink clearly** - Close both eyes twice quickly
✅ **Center between actions** - Return to center after each gesture

### Menu Selection
✅ **Patience** - Wait full 1.5s for selection
✅ **Watch progress bar** - Visual feedback shows selection
✅ **One at a time** - Complete selection before next action
✅ **Close when done** - Double blink to close menu

---

## Customization

### Changing Application Paths
Edit `universal_controller.py`:
```python
self.applications = {
    'chrome': r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    'edge': r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
    # Add your own applications here
}
```

### Adjusting Selection Time
Edit `ui_overlay.py`:
```python
self.gaze_hold_threshold = 1.5  # Change to your preference (in seconds)
```

### Adding Smart Home Integration
Edit `universal_controller.py`:
```python
def control_smart_device(self, device_key, action):
    # Add your smart home API calls here
    # Examples: IFTTT webhooks, Home Assistant REST API
```

---

## Troubleshooting

### Menu Not Opening
- Check calibration is at 100%
- Ensure you're in UNIVERSAL mode (check header)
- Double blink more deliberately
- Check debug metrics (press D to toggle)

### Selection Not Working
- Hold gaze steady for full 1.5 seconds
- Look directly at menu item
- Check gaze direction indicator
- Try adjusting selection time in ui_overlay.py

### Application Not Launching
- Verify application path in universal_controller.py
- Check if app is installed on your system
- Try running as administrator
- Check terminal for error messages

### Controls Feel Sluggish
- Adjust thresholds in gesture_detector.py
- Improve lighting conditions
- Reduce background processing on computer
- Check FPS counter (should be ~30)

---

## Advanced Features

### Context Switching Workflow
For maximum efficiency, organize your workflow by context:

**Example: Productivity Session**
1. Start in APPS context → Launch VS Code
2. Switch to MOUSE context → Navigate code
3. Switch to QUICK_ACTIONS → Copy/paste code
4. Switch to MEDIA context → Play focus music

### Multi-Device Control (Future)
Smart home integration allows control of:
- Smart lights (brightness, color)
- Thermostats (temperature)
- Smart plugs (on/off)
- Speakers (volume, playback)
- Locks and security systems

Requires API setup - see smart home documentation for your platform.

---

## Keyboard Reference

| Key | Action |
|-----|--------|
| **Q** | Quit application |
| **TAB** | Cycle control mode (Universal→Mouse→Laptop) |
| **SPACE** | Cycle context (in Universal mode) |
| **M** | Cycle sub-mode (in Mouse/Laptop mode) |
| **S** | Toggle landmark visualization |
| **D** | Toggle debug metrics |
| **+/-** | Adjust mouse speed (in Mouse mode) |

---

## Eye Gesture Reference

| Gesture | Action |
|---------|--------|
| **Double Blink** | Open/close menu, click, or context action |
| **Look Left** | Move cursor left, previous track, or menu navigation |
| **Look Right** | Move cursor right, next track, or menu navigation |
| **Look Up** | Move cursor up, volume up |
| **Look Down** | Move cursor down, volume down |
| **Gaze Hold (1.5s)** | Select menu item |

---

## Future Enhancements

### Planned Features
- [ ] Phone/tablet remote control via network
- [ ] Voice command integration
- [ ] Custom gesture recording
- [ ] Profile system for multiple users
- [ ] Cloud sync of settings
- [ ] Integration with more smart home platforms
- [ ] Accessibility improvements
- [ ] Multi-monitor support

### Smart Home APIs to Integrate
- **Home Assistant** - REST API or WebSocket
- **IFTTT** - Webhook triggers
- **Google Home** - Google Assistant API
- **Amazon Alexa** - Alexa Skills
- **Apple HomeKit** - HAP-python
- **Philips Hue** - Direct bridge API
- **MQTT** - For custom IoT devices

---

## Support and Feedback

### Common Issues
Most issues can be resolved by:
1. Restarting the application
2. Checking camera permissions
3. Improving lighting conditions
4. Re-calibrating

### Debug Mode
Press **D** to see detailed metrics:
- Eye aspect ratios
- Gaze ratios
- Frame rate
- Gesture detection status

### Performance Optimization
For best performance:
- Close unnecessary applications
- Use dedicated USB camera (if available)
- Ensure Python has enough system resources
- Update graphics drivers

---

## Conclusion

The Universal Eye Controller puts complete computer control at your eyes' command. Whether launching apps, controlling media, adjusting settings, or managing smart devices, everything is accessible through intuitive eye gestures and menu-based selection.

**Start simple**: Begin with the APPS context to launch programs. As you get comfortable, explore other contexts and discover the full power of eye-based control!

---

**Version**: 1.0  
**Last Updated**: 2024  
**Author**: AI Eye Gesture Control Project
