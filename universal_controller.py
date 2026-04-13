"""
Universal Eye Control Hub
Centralized controller for laptop, applications, smart devices, and more
"""

import pyautogui
import subprocess
import time
import os
import json


class UniversalController:
    """
    Universal controller that manages different control contexts
    """
    
    def __init__(self):
        """Initialize universal controller"""
        
        # Control contexts
        self.CONTEXTS = {
            'MOUSE': 'Mouse Pointer Control',
            'APPS': 'Application Launcher',
            'SYSTEM': 'System Controls',
            'SMART_HOME': 'Smart Home Devices',
            'MEDIA': 'Media Player Control',
            'QUICK_ACTIONS': 'Quick Actions Menu'
        }
        
        self.current_context = 'MOUSE'
        
        # Application paths (customize for your system)
        self.applications = {
            'chrome': {
                'name': 'Google Chrome',
                'path': 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
                'alt_command': 'start chrome'
            },
            'edge': {
                'name': 'Microsoft Edge',
                'path': 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
                'alt_command': 'start msedge'
            },
            'vscode': {
                'name': 'VS Code',
                'path': 'C:\\Users\\{user}\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe',
                'alt_command': 'code'
            },
            'notepad': {
                'name': 'Notepad',
                'path': 'notepad.exe',
                'alt_command': 'notepad'
            },
            'calculator': {
                'name': 'Calculator',
                'path': 'calc.exe',
                'alt_command': 'calc'
            },
            'explorer': {
                'name': 'File Explorer',
                'path': 'explorer.exe',
                'alt_command': 'explorer'
            },
            'spotify': {
                'name': 'Spotify',
                'path': 'C:\\Users\\{user}\\AppData\\Roaming\\Spotify\\Spotify.exe',
                'alt_command': 'start spotify:'
            },
            'discord': {
                'name': 'Discord',
                'path': 'C:\\Users\\{user}\\AppData\\Local\\Discord\\app-*\\Discord.exe',
                'alt_command': 'start discord:'
            }
        }
        
        # System actions
        self.system_actions = {
            'lock': 'Lock Computer',
            'sleep': 'Sleep Mode',
            'shutdown': 'Shutdown',
            'restart': 'Restart',
            'volume_up': 'Volume Up',
            'volume_down': 'Volume Down',
            'mute': 'Mute/Unmute',
            'brightness_up': 'Brightness Up',
            'brightness_down': 'Brightness Down',
            'minimize_all': 'Show Desktop',
            'task_view': 'Task View',
            'screenshot': 'Take Screenshot'
        }
        
        # Smart home devices (framework for integration)
        self.smart_devices = {
            'living_room_light': {'name': 'Living Room Light', 'state': 'off', 'type': 'light'},
            'bedroom_light': {'name': 'Bedroom Light', 'state': 'off', 'type': 'light'},
            'desk_lamp': {'name': 'Desk Lamp', 'state': 'off', 'type': 'light'},
            'smart_plug': {'name': 'Smart Plug', 'state': 'off', 'type': 'plug'},
            'thermostat': {'name': 'Thermostat', 'state': '72°F', 'type': 'thermostat'}
        }
        
        # Media control
        self.media_controls = {
            'play_pause': 'Play/Pause',
            'next': 'Next Track',
            'previous': 'Previous Track',
            'volume_up': 'Volume Up',
            'volume_down': 'Volume Down',
            'mute': 'Mute'
        }
        
        # Quick actions
        self.quick_actions = {
            'copy': 'Copy (Ctrl+C)',
            'paste': 'Paste (Ctrl+V)',
            'undo': 'Undo (Ctrl+Z)',
            'redo': 'Redo (Ctrl+Y)',
            'save': 'Save (Ctrl+S)',
            'search': 'Search (Ctrl+F)',
            'new_tab': 'New Tab (Ctrl+T)',
            'close_tab': 'Close Tab (Ctrl+W)',
            'refresh': 'Refresh (F5)',
            'fullscreen': 'Fullscreen (F11)'
        }
        
        # State
        self.last_action = None
        self.last_action_time = 0
        
    def set_context(self, context):
        """
        Switch control context
        
        Args:
            context: Context name from CONTEXTS
        """
        if context in self.CONTEXTS:
            self.current_context = context
            self.last_action = f"Switched to {self.CONTEXTS[context]}"
            self.last_action_time = time.time()
            print(f"\n>>> {self.CONTEXTS[context]} <<<\n")
            return True
        return False
    
    def cycle_context(self):
        """Cycle through contexts"""
        contexts = list(self.CONTEXTS.keys())
        current_index = contexts.index(self.current_context)
        next_index = (current_index + 1) % len(contexts)
        self.set_context(contexts[next_index])
    
    # ==================== APPLICATION LAUNCHER ====================
    
    def launch_application(self, app_key):
        """
        Launch an application
        
        Args:
            app_key: Application key from self.applications
        """
        if app_key not in self.applications:
            return False
        
        app = self.applications[app_key]
        
        try:
            # Try direct path first
            if os.path.exists(app['path']):
                subprocess.Popen(app['path'])
            else:
                # Try alternative command
                os.system(app['alt_command'])
            
            self._update_action(f"Launched {app['name']}")
            print(f"Launched: {app['name']}")
            return True
            
        except Exception as e:
            print(f"Error launching {app['name']}: {e}")
            return False
    
    def close_active_window(self):
        """Close currently active window"""
        try:
            pyautogui.hotkey('alt', 'f4')
            self._update_action("Closed Window")
            return True
        except Exception as e:
            print(f"Error closing window: {e}")
            return False
    
    def switch_window(self, direction='next'):
        """
        Switch between open windows
        
        Args:
            direction: 'next' or 'previous'
        """
        try:
            if direction == 'next':
                pyautogui.hotkey('alt', 'tab')
            else:
                pyautogui.hotkey('alt', 'shift', 'tab')
            
            self._update_action(f"Switched Window ({direction})")
            return True
        except Exception as e:
            print(f"Error switching window: {e}")
            return False
    
    # ==================== SYSTEM CONTROLS ====================
    
    def execute_system_action(self, action_key):
        """
        Execute system action
        
        Args:
            action_key: Action key from self.system_actions
        """
        if action_key not in self.system_actions:
            return False
        
        try:
            if action_key == 'lock':
                os.system('rundll32.exe user32.dll,LockWorkStation')
            elif action_key == 'sleep':
                os.system('rundll32.exe powrprof.dll,SetSuspendState 0,1,0')
            elif action_key == 'shutdown':
                os.system('shutdown /s /t 5')
            elif action_key == 'restart':
                os.system('shutdown /r /t 5')
            elif action_key == 'volume_up':
                pyautogui.press('volumeup')
            elif action_key == 'volume_down':
                pyautogui.press('volumedown')
            elif action_key == 'mute':
                pyautogui.press('volumemute')
            elif action_key == 'brightness_up':
                pyautogui.press('brightnessup')
            elif action_key == 'brightness_down':
                pyautogui.press('brightnessdown')
            elif action_key == 'minimize_all':
                pyautogui.hotkey('win', 'd')
            elif action_key == 'task_view':
                pyautogui.hotkey('win', 'tab')
            elif action_key == 'screenshot':
                pyautogui.hotkey('win', 'shift', 's')
            else:
                return False
            
            self._update_action(self.system_actions[action_key])
            return True
            
        except Exception as e:
            print(f"Error executing system action: {e}")
            return False
    
    # ==================== SMART HOME CONTROL ====================
    
    def control_smart_device(self, device_key, action='toggle'):
        """
        Control smart home device
        
        Args:
            device_key: Device key from self.smart_devices
            action: 'toggle', 'on', 'off', or specific command
        """
        if device_key not in self.smart_devices:
            return False
        
        device = self.smart_devices[device_key]
        
        # This is a framework - implement actual smart home API integration
        # Examples: Home Assistant, Google Home, Alexa, IFTTT, etc.
        
        print(f"Smart Home Command: {action} for {device['name']}")
        
        if device['type'] == 'light':
            if action == 'toggle':
                device['state'] = 'on' if device['state'] == 'off' else 'off'
            else:
                device['state'] = action
            
            self._update_action(f"{device['name']}: {device['state']}")
            
            # TODO: Integrate with actual smart home API
            # Example: requests.post(smart_home_api_url, data={...})
            
            return True
        
        return False
    
    # ==================== MEDIA CONTROLS ====================
    
    def execute_media_control(self, control_key):
        """
        Execute media control
        
        Args:
            control_key: Control key from self.media_controls
        """
        if control_key not in self.media_controls:
            return False
        
        try:
            if control_key == 'play_pause':
                pyautogui.press('playpause')
            elif control_key == 'next':
                pyautogui.press('nexttrack')
            elif control_key == 'previous':
                pyautogui.press('prevtrack')
            elif control_key == 'volume_up':
                pyautogui.press('volumeup')
            elif control_key == 'volume_down':
                pyautogui.press('volumedown')
            elif control_key == 'mute':
                pyautogui.press('volumemute')
            
            self._update_action(self.media_controls[control_key])
            return True
            
        except Exception as e:
            print(f"Error executing media control: {e}")
            return False
    
    # ==================== QUICK ACTIONS ====================
    
    def execute_quick_action(self, action_key):
        """
        Execute quick action
        
        Args:
            action_key: Action key from self.quick_actions
        """
        if action_key not in self.quick_actions:
            return False
        
        try:
            if action_key == 'copy':
                pyautogui.hotkey('ctrl', 'c')
            elif action_key == 'paste':
                pyautogui.hotkey('ctrl', 'v')
            elif action_key == 'undo':
                pyautogui.hotkey('ctrl', 'z')
            elif action_key == 'redo':
                pyautogui.hotkey('ctrl', 'y')
            elif action_key == 'save':
                pyautogui.hotkey('ctrl', 's')
            elif action_key == 'search':
                pyautogui.hotkey('ctrl', 'f')
            elif action_key == 'new_tab':
                pyautogui.hotkey('ctrl', 't')
            elif action_key == 'close_tab':
                pyautogui.hotkey('ctrl', 'w')
            elif action_key == 'refresh':
                pyautogui.press('f5')
            elif action_key == 'fullscreen':
                pyautogui.press('f11')
            
            self._update_action(self.quick_actions[action_key])
            return True
            
        except Exception as e:
            print(f"Error executing quick action: {e}")
            return False
    
    # ==================== HELPER METHODS ====================
    
    def _update_action(self, action_name):
        """Update last action"""
        self.last_action = action_name
        self.last_action_time = time.time()
        print(f"Action: {action_name}")
    
    def get_last_action(self, max_age=2.0):
        """Get last action if recent"""
        if self.last_action is None:
            return None
        
        current_time = time.time()
        age = current_time - self.last_action_time
        
        if age <= max_age:
            return self.last_action
        
        return None
    
    def get_context_items(self):
        """
        Get items for current context
        
        Returns:
            dict: Available items/actions for current context
        """
        if self.current_context == 'APPS':
            return self.applications
        elif self.current_context == 'SYSTEM':
            return self.system_actions
        elif self.current_context == 'SMART_HOME':
            return self.smart_devices
        elif self.current_context == 'MEDIA':
            return self.media_controls
        elif self.current_context == 'QUICK_ACTIONS':
            return self.quick_actions
        else:
            return {}
    
    def get_context_info(self):
        """Get current context information"""
        return {
            'context': self.current_context,
            'name': self.CONTEXTS[self.current_context],
            'items': self.get_context_items()
        }
