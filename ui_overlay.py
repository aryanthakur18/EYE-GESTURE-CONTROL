"""
UI Overlay Manager
Creates interactive overlays for eye-controlled menus and selection
"""

import cv2
import numpy as np
import time


class UIOverlay:
    """
    Manages UI overlays for eye-controlled selection
    """
    
    def __init__(self):
        """Initialize UI overlay system"""
        
        # UI state
        self.show_menu = False
        self.menu_items = []
        self.selected_index = 0
        self.last_selection_time = 0
        self.selection_hold_time = 1.0  # Faster selection - reduced from 1.5s
        
        # Grid layout
        self.grid_rows = 3
        self.grid_cols = 3
        self.grid_mode = False
        
        # Colors
        self.color_primary = (0, 255, 255)  # Cyan
        self.color_selected = (0, 255, 0)  # Green
        self.color_bg = (0, 0, 0)  # Black
        self.color_text = (255, 255, 255)  # White
        self.color_highlight = (255, 100, 255)  # Pink
        
        # Selection tracking
        self.gaze_on_item_start = None
        self.gaze_on_item_index = -1
        
    def show_context_menu(self, frame, items, context_name):
        """
        Draw context menu overlay
        
        Args:
            frame: Video frame
            items: Dictionary of items to display
            context_name: Name of current context
        """
        height, width = frame.shape[:2]
        
        # Convert items dict to list
        self.menu_items = list(items.items())
        
        if not self.menu_items:
            return
        
        # Calculate menu dimensions
        menu_width = 400
        menu_height = min(600, 60 + len(self.menu_items) * 50)
        menu_x = (width - menu_width) // 2
        menu_y = (height - menu_height) // 2
        
        # Draw semi-transparent background
        overlay = frame.copy()
        cv2.rectangle(overlay, (menu_x, menu_y), 
                     (menu_x + menu_width, menu_y + menu_height),
                     self.color_bg, -1)
        cv2.addWeighted(overlay, 0.85, frame, 0.15, 0, frame)
        
        # Draw border
        cv2.rectangle(frame, (menu_x, menu_y),
                     (menu_x + menu_width, menu_y + menu_height),
                     self.color_primary, 2)
        
        # Draw header
        header_text = f"🎯 {context_name}"
        cv2.putText(frame, header_text, (menu_x + 20, menu_y + 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, self.color_primary, 2)
        
        # Draw instruction
        instruction = "Look at item for 1.5s to select"
        cv2.putText(frame, instruction, (menu_x + 20, menu_y + 55),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
        
        # Draw menu items
        item_y = menu_y + 80
        for i, (key, value) in enumerate(self.menu_items):
            # Get display name
            if isinstance(value, dict):
                display_name = value.get('name', key)
            else:
                display_name = value
            
            # Check if item is being gazed at
            is_selected = (i == self.gaze_on_item_index)
            
            # Item background
            item_color = self.color_selected if is_selected else (40, 40, 40)
            cv2.rectangle(frame, (menu_x + 10, item_y - 30),
                         (menu_x + menu_width - 10, item_y + 5),
                         item_color, -1 if is_selected else 1)
            
            # Item text
            text_color = self.color_text if is_selected else (180, 180, 180)
            cv2.putText(frame, f"{i+1}. {display_name}", (menu_x + 25, item_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, text_color, 2 if is_selected else 1)
            
            # Show progress bar if being selected
            if is_selected and self.gaze_on_item_start:
                elapsed = time.time() - self.gaze_on_item_start
                progress = min(elapsed / self.selection_hold_time, 1.0)
                
                bar_width = int((menu_width - 40) * progress)
                cv2.rectangle(frame, (menu_x + 20, item_y + 10),
                             (menu_x + 20 + bar_width, item_y + 15),
                             self.color_highlight, -1)
            
            item_y += 50
        
        # Draw footer
        footer = "ESC to close | Number keys to quick select"
        cv2.putText(frame, footer, (menu_x + 20, menu_y + menu_height - 15),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (150, 150, 150), 1)
    
    def show_grid_overlay(self, frame, context_name):
        """
        Show 3x3 grid overlay for zone-based selection
        
        Args:
            frame: Video frame
            context_name: Name of current context
        """
        height, width = frame.shape[:2]
        
        # Draw grid lines
        cell_width = width // self.grid_cols
        cell_height = height // self.grid_rows
        
        overlay = frame.copy()
        
        # Vertical lines
        for i in range(1, self.grid_cols):
            x = i * cell_width
            cv2.line(overlay, (x, 0), (x, height), self.color_primary, 2)
        
        # Horizontal lines
        for i in range(1, self.grid_rows):
            y = i * cell_height
            cv2.line(overlay, (0, y), (width, y), self.color_primary, 2)
        
        cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)
        
        # Label zones
        zone_labels = [
            "Top-Left", "Top-Center", "Top-Right",
            "Mid-Left", "Center", "Mid-Right",
            "Bot-Left", "Bot-Center", "Bot-Right"
        ]
        
        for row in range(self.grid_rows):
            for col in range(self.grid_cols):
                zone_idx = row * self.grid_cols + col
                center_x = col * cell_width + cell_width // 2
                center_y = row * cell_height + cell_height // 2
                
                label = zone_labels[zone_idx]
                text_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0]
                text_x = center_x - text_size[0] // 2
                text_y = center_y + text_size[1] // 2
                
                # Draw text background
                cv2.rectangle(frame, (text_x - 10, text_y - text_size[1] - 5),
                             (text_x + text_size[0] + 10, text_y + 5),
                             self.color_bg, -1)
                
                cv2.putText(frame, label, (text_x, text_y),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, self.color_primary, 2)
    
    def show_quick_access_bar(self, frame, quick_actions):
        """
        Show quick access bar at bottom
        
        Args:
            frame: Video frame
            quick_actions: List of quick action names
        """
        height, width = frame.shape[:2]
        
        bar_height = 80
        bar_y = height - bar_height
        
        # Draw bar background
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, bar_y), (width, height), self.color_bg, -1)
        cv2.addWeighted(overlay, 0.8, frame, 0.2, 0, frame)
        
        # Draw border
        cv2.line(frame, (0, bar_y), (width, bar_y), self.color_primary, 2)
        
        # Draw quick actions
        num_actions = len(quick_actions)
        action_width = width // num_actions
        
        for i, action in enumerate(quick_actions):
            x = i * action_width
            center_x = x + action_width // 2
            
            # Draw separator
            if i > 0:
                cv2.line(frame, (x, bar_y), (x, height), (100, 100, 100), 1)
            
            # Draw action text
            text_size = cv2.getTextSize(action, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)[0]
            text_x = center_x - text_size[0] // 2
            text_y = bar_y + 30
            
            cv2.putText(frame, action, (text_x, text_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, self.color_text, 1)
            
            # Draw key hint
            key_hint = f"F{i+1}"
            hint_size = cv2.getTextSize(key_hint, cv2.FONT_HERSHEY_SIMPLEX, 0.4, 1)[0]
            hint_x = center_x - hint_size[0] // 2
            hint_y = bar_y + 55
            
            cv2.putText(frame, key_hint, (hint_x, hint_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (150, 150, 150), 1)
    
    def show_context_indicator(self, frame, context_name, context_color=None):
        """
        Show current context indicator
        
        Args:
            frame: Video frame
            context_name: Name of current context
            context_color: Optional custom color
        """
        if context_color is None:
            context_color = self.color_highlight
        
        height, width = frame.shape[:2]
        
        # Position at top-right
        text = f"🎮 {context_name}"
        text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0]
        
        x = width - text_size[0] - 30
        y = 40
        
        # Background
        cv2.rectangle(frame, (x - 10, y - 30), (x + text_size[0] + 10, y + 10),
                     self.color_bg, -1)
        cv2.rectangle(frame, (x - 10, y - 30), (x + text_size[0] + 10, y + 10),
                     context_color, 2)
        
        # Text
        cv2.putText(frame, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, context_color, 2)
    
    def process_gaze_selection(self, gaze_direction):
        """
        Process gaze for menu selection
        
        Args:
            gaze_direction: Current gaze direction
            
        Returns:
            int or None: Selected item index if selection complete
        """
        if not self.show_menu or not self.menu_items:
            return None
        
        # Map gaze to menu item
        new_index = -1
        
        if gaze_direction == "up" and self.gaze_on_item_index > 0:
            new_index = self.gaze_on_item_index - 1
        elif gaze_direction == "down" and self.gaze_on_item_index < len(self.menu_items) - 1:
            new_index = self.gaze_on_item_index + 1
        elif gaze_direction in ["left", "right", "center"]:
            new_index = self.gaze_on_item_index
        
        # Update gaze tracking
        current_time = time.time()
        
        if new_index != self.gaze_on_item_index:
            self.gaze_on_item_index = new_index
            self.gaze_on_item_start = current_time if new_index >= 0 else None
            return None
        
        # Check if held long enough
        if self.gaze_on_item_start and new_index >= 0:
            elapsed = current_time - self.gaze_on_item_start
            if elapsed >= self.selection_hold_time:
                # Selection complete!
                selected_key = self.menu_items[new_index][0]
                self.gaze_on_item_start = None
                return selected_key
        
        return None
    
    def get_zone_from_gaze(self, gaze_direction):
        """
        Get zone index from gaze direction (for 3x3 grid)
        
        Args:
            gaze_direction: Current gaze direction
            
        Returns:
            int: Zone index (0-8) or -1
        """
        zone_map = {
            'up-left': 0, 'up': 1, 'up-right': 2,
            'left': 3, 'center': 4, 'right': 5,
            'down-left': 6, 'down': 7, 'down-right': 8
        }
        
        # Simplified mapping
        simple_map = {
            'up': 1,
            'down': 7,
            'left': 3,
            'right': 5,
            'center': 4
        }
        
        return simple_map.get(gaze_direction, -1)
    
    def toggle_menu(self):
        """Toggle menu visibility"""
        self.show_menu = not self.show_menu
        if not self.show_menu:
            self.gaze_on_item_index = -1
            self.gaze_on_item_start = None
        return self.show_menu
    
    def toggle_grid(self):
        """Toggle grid overlay"""
        self.grid_mode = not self.grid_mode
        return self.grid_mode
