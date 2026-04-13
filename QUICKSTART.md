# 🎯 Universal Eye Controller - Quick Start

## What You Have Now

You now have a **fully functional universal eye controller** that lets you control your entire computer with just your eyes! This includes:

✅ **App Launcher** - Open Chrome, VS Code, Calculator, and more  
✅ **System Controls** - Adjust volume, brightness, lock computer, shutdown  
✅ **Mouse Control** - Move cursor and click using eye gaze  
✅ **Media Controls** - Play/pause, next/previous track  
✅ **Quick Actions** - Copy, paste, save, and common shortcuts  
✅ **Smart Home Framework** - Ready for integration with your smart devices  
✅ **Menu System** - Visual UI with gaze-based selection  

---

## How to Use (Simple!)

### 1. Start the Application
```bash
cd "d:\AI EYE GESTURE"
.venv\Scripts\python.exe main.py
```

A window will open showing your webcam feed with UI overlays.

### 2. Let It Calibrate
- Look straight at the camera for ~1 second
- You'll see "Calibrating... XX%" in the header
- When it hits 100%, you're ready!

### 3. Open the Menu
**Double blink** (close both eyes twice quickly)
- A menu will appear in the center of the screen

### 4. Select an Item
- **Look at the item** you want to select
- **Hold your gaze** for 1.5 seconds
- Watch the progress bar fill up
- Item launches/executes automatically!

### 5. Change Context
Press **SPACE** on keyboard to cycle through:
- **APPS** - Launch applications
- **SYSTEM** - System controls
- **MOUSE** - Cursor control
- **MEDIA** - Playback controls
- **SMART_HOME** - Smart devices
- **QUICK_ACTIONS** - Shortcuts

---

## Example Workflows

### 🌐 Opening Chrome
1. Make sure mode shows "Context: APPS" (press SPACE until it does)
2. Double blink to open menu
3. Look at "Chrome" 
4. Wait 1.5 seconds
5. Chrome opens!

### 🔊 Adjusting Volume
**Option A - Quick Action:**
1. Press SPACE until "Context: SYSTEM"
2. Look UP = Volume up
3. Look DOWN = Volume down

**Option B - Menu:**
1. Press SPACE until "Context: SYSTEM"
2. Double blink for menu
3. Look at "Volume Up" or "Volume Down"
4. Wait 1.5 seconds

### 🎵 Controlling Music
1. Press SPACE until "Context: MEDIA"
2. Look LEFT = Previous track
3. Look RIGHT = Next track
4. Double Blink = Play/Pause

### 🖱️ Moving Mouse Pointer
1. Press SPACE until "Context: MOUSE"
2. Look in any direction to move cursor
3. Double blink to click

---

## All Controls at a Glance

### Eye Gestures
| Gesture | Effect |
|---------|--------|
| **Double Blink** | Open menu / Click / Action |
| **Look Left** | Move left / Previous / Navigate |
| **Look Right** | Move right / Next / Navigate |
| **Look Up** | Move up / Volume up |
| **Look Down** | Move down / Volume down |
| **Gaze Hold 1.5s** | Select menu item |

### Keyboard Shortcuts
| Key | Effect |
|-----|--------|
| **Q** | Quit |
| **TAB** | Switch mode (Universal/Mouse/Laptop) |
| **SPACE** | Change context |
| **D** | Show/hide debug info |
| **S** | Show/hide eye landmarks |
| **M** | Change sub-mode |

---

## Three Main Modes

### 1. Universal Mode (DEFAULT)
**Best for**: General computer control, launching apps, system management

**How it works**: Menu-based selection with 6 contexts

**Use when**: You want maximum flexibility and control over everything

### 2. Mouse Mode (TAB once)
**Best for**: Precise cursor positioning, clicking buttons

**How it works**: Direct eye-to-cursor mapping, continuous movement

**Use when**: You need to click something or navigate UI elements

### 3. Laptop Mode (TAB twice)
**Best for**: Browsing web, watching videos, presentations

**How it works**: Pre-programmed keyboard shortcuts for common tasks

**Use when**: You're in a specific app and want optimized controls

---

## Current Context Guide

### When in APPS Context
You can launch:
- Chrome
- Edge
- VS Code
- Notepad
- Calculator
- File Explorer
- Spotify
- Discord

### When in SYSTEM Context
**Quick Actions** (no menu needed):
- Look UP → Volume up
- Look DOWN → Volume down

**Menu Actions** (double blink first):
- Lock computer
- Sleep / Shutdown
- Brightness controls
- Show desktop
- Task view
- Screenshot

### When in MOUSE Context
- Look to move cursor
- Double blink to click
- No menu needed - direct control!

### When in MEDIA Context
**Quick Actions** (no menu needed):
- Look LEFT → Previous track
- Look RIGHT → Next track
- Double Blink → Play/Pause

**Menu Actions** (double blink first):
- Stop
- Volume controls
- Mute

### When in SMART_HOME Context
**Menu Actions** (double blink first):
- Control lights
- Adjust thermostat
- Toggle fan
- Control any smart device

*Note: Requires API setup - see UNIVERSAL_CONTROLLER_GUIDE.md*

### When in QUICK_ACTIONS Context
**Menu Actions** (double blink first):
- Copy / Paste
- Undo / Redo
- Select All
- New Tab / Close Tab
- Find / Save / Refresh

---

## Tips for Success

### 👀 Eye Tracking Tips
- Ensure good lighting on your face
- Sit 50-70cm from camera
- Look deliberately in each direction
- Return gaze to center between actions

### 🎯 Menu Selection Tips
- Be patient - wait the full 1.5 seconds
- Keep your gaze steady on the item
- Watch the progress bar fill
- If you change your mind, look away

### 🔧 Troubleshooting
**Menu won't open?**
- Make sure calibration reached 100%
- Double blink more clearly
- Check you're in Universal mode

**Selection not working?**
- Hold gaze steady for full 1.5s
- Look directly at the item
- Ensure good lighting

**App won't launch?**
- Check if app is installed
- Edit paths in universal_controller.py
- Run application as administrator

---

## What's Next?

### Immediate Next Steps
1. ✅ Application is running
2. ✅ Try launching an app (APPS context)
3. ✅ Test media controls (MEDIA context)
4. ✅ Adjust system volume (SYSTEM context)
5. ✅ Try mouse control (MOUSE context)

### Future Enhancements
Want to customize? Here's what you can do:

**Add Your Own Apps**
Edit `universal_controller.py` line 28-36:
```python
'your_app': r'C:\Path\To\Your\App.exe'
```

**Change Selection Time**
Edit `ui_overlay.py` line 15:
```python
self.gaze_hold_threshold = 1.5  # Change this number
```

**Smart Home Setup**
See UNIVERSAL_CONTROLLER_GUIDE.md for detailed integration instructions

---

## File Structure

```
d:\AI EYE GESTURE\
├── main.py                          # Main application
├── eye_tracker.py                   # MediaPipe integration
├── gesture_detector.py              # Blink & gaze detection
├── universal_controller.py          # Universal control hub
├── ui_overlay.py                    # Menu system
├── mouse_controller.py              # Mouse control
├── laptop_controller.py             # Laptop app control
├── controller.py                    # Basic controller
├── requirements.txt                 # Dependencies
├── face_landmarker.task            # AI model
├── UNIVERSAL_CONTROLLER_GUIDE.md   # Full documentation
├── MOUSE_CONTROL_GUIDE.md          # Mouse control guide
├── README.md                        # Laptop control guide
└── QUICKSTART.md                   # This file!
```

---

## Common Scenarios

### 📝 Working Session
1. Launch VS Code (APPS context)
2. Switch to MOUSE context for clicking
3. Use QUICK_ACTIONS for copy/paste
4. Play music (MEDIA context)

### 🎬 Movie Time
1. Launch browser (APPS context)
2. Switch to MOUSE context to click play
3. Use MEDIA context for playback control
4. Adjust volume (SYSTEM context)

### 💡 Smart Home Control
1. Switch to SMART_HOME context
2. Double blink for menu
3. Select device to control
4. Toggle or adjust as needed

---

## Need Help?

1. **Press D** - See debug metrics (EAR, gaze ratios, FPS)
2. **Press S** - See eye landmarks for tracking visualization
3. **Read UNIVERSAL_CONTROLLER_GUIDE.md** - Full detailed guide
4. **Restart app** - Fixes most calibration issues

---

## Summary

You now have eye control over:
- ✅ Application launching
- ✅ System settings
- ✅ Mouse cursor
- ✅ Media playback
- ✅ Quick actions
- ✅ Smart home (with API setup)

**Start with APPS context** → Launch something → Get comfortable → Explore other contexts!

The future of hands-free computing is at your eyes' command! 👁️✨

---

**Enjoy your Universal Eye Controller!**
