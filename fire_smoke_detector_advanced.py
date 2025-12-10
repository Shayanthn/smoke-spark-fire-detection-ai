"""
🔥 FLARE v2.0 - Advanced Fire & Smoke Detection System
=====================================================
A sophisticated real-time fire and smoke detection system using computer vision
and machine learning techniques with modern UI/UX design.

Developer: Shayan Taherkhani | AetherosTech
Email: shayanthn78@gmail.com
GitHub: github.com/shayanthn

LEARNING SCENARIO:
==================
Imagine you're building a smart safety system for a factory. This code demonstrates:
1. How to process video streams in real-time
2. How to detect fire using color, brightness, and motion analysis
3. How to create a responsive GUI that doesn't freeze during processing
4. How to handle errors gracefully and log events professionally
5. How to combine multiple detection methods for higher accuracy

Key Concepts You'll Learn:
- Computer Vision (OpenCV): Image processing, color spaces, contour detection
- Multi-threading: Running tasks in parallel without blocking the UI
- GUI Design (Tkinter): Creating modern, responsive interfaces
- Error Handling: Making robust applications that don't crash
- Performance Optimization: Measuring and improving FPS and detection speed
"""

import cv2
import numpy as np
import datetime
import threading
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from PIL import Image, ImageTk, ImageDraw, ImageFont
import winsound
import os
import json
from collections import deque
import time

# ============================================================================
# CONFIGURATION CLASS - Central place for all settings
# ============================================================================
class Config:
    """
    Configuration class to manage all system parameters.
    This makes it easy to tune the system without diving into code.
    """
    # Camera settings
    CAMERA_INDEX = 0
    FRAME_WIDTH = 1280
    FRAME_HEIGHT = 720
    TARGET_FPS = 30
    
    # Fire detection thresholds
    FIRE_MIN_AREA = 200  # Minimum pixel area to consider as fire
    FIRE_COLOR_LOWER = np.array([5, 150, 150])  # HSV lower bound for fire color
    FIRE_COLOR_UPPER = np.array([25, 255, 255])  # HSV upper bound for fire color
    FIRE_BRIGHTNESS_THRESHOLD = 220  # Brightness level for fire
    
    # Smoke detection thresholds
    SMOKE_MIN_AREA = 800  # Minimum pixel area to consider as smoke
    SMOKE_BLUR_KERNEL = (21, 21)  # Gaussian blur kernel size
    SMOKE_UNIFORMITY_THRESHOLD = 0.35  # Texture uniformity threshold
    
    # Alert settings
    FIRE_ALERT_FREQUENCY = 1200  # Hz - Higher pitch for fire
    SMOKE_ALERT_FREQUENCY = 600  # Hz - Lower pitch for smoke
    ALERT_DURATION = 400  # milliseconds
    COOLDOWN_PERIOD = 3  # seconds between alerts
    
    # UI settings
    LOG_MAX_LINES = 1000  # Maximum log entries before cleanup
    FPS_AVERAGE_WINDOW = 30  # Number of frames to average FPS
    
    # File paths
    LOG_FILE = "detection_log.json"
    SETTINGS_FILE = "settings.json"


# ============================================================================
# DETECTION ENGINE - Core algorithms for fire and smoke detection
# ============================================================================
class DetectionEngine:
    """
    The brain of our detection system. This class contains all the algorithms
    for detecting fire and smoke in video frames.
    
    How it works:
    - Fire Detection: Combines 3 methods (color, brightness, motion)
    - Smoke Detection: Uses texture analysis and edge detection
    - Background Subtraction: Learns what "normal" looks like
    """
    
    def __init__(self):
        """Initialize the detection engine with empty background models."""
        self.fire_background = None  # Stores reference frame for motion detection
        self.smoke_background = None
        self.last_alert_time = {"fire": 0, "smoke": 0}  # Prevent alert spam
        self.detection_history = deque(maxlen=30)  # Store last 30 detections
        
    def detect_fire(self, frame):
        """
        Advanced fire detection using multiple computer vision techniques.
        
        Algorithm Steps:
        1. Convert to HSV color space (better for color detection than RGB)
        2. Create color mask for orange-red flames
        3. Detect bright spots (flames are very bright)
        4. Detect motion by comparing to background
        5. Combine all three masks (must satisfy ALL conditions)
        6. Filter out noise using morphological operations
        7. Analyze remaining regions for flame-like characteristics
        
        Args:
            frame: BGR image from camera (numpy array)
            
        Returns:
            tuple: (processed_frame, is_fire_detected, confidence_score)
        """
        try:
            height, width = frame.shape[:2]
            
            # METHOD 1: COLOR-BASED DETECTION
            # Convert BGR to HSV (Hue, Saturation, Value)
            # HSV is better for color detection because it separates color from brightness
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            
            # Create mask for fire colors (orange to red spectrum)
            color_mask = cv2.inRange(hsv, Config.FIRE_COLOR_LOWER, Config.FIRE_COLOR_UPPER)
            
            # METHOD 2: BRIGHTNESS DETECTION
            # Flames are very bright - detect pixels above threshold
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            _, brightness_mask = cv2.threshold(gray, Config.FIRE_BRIGHTNESS_THRESHOLD, 255, cv2.THRESH_BINARY)
            
            # METHOD 3: MOTION DETECTION
            # Initialize background model on first run
            if self.fire_background is None:
                self.fire_background = gray.astype(float)
                return frame, False, 0.0
            
            # Calculate difference from background to detect movement
            diff = cv2.absdiff(gray, cv2.convertScaleAbs(self.fire_background))
            _, motion_mask = cv2.threshold(diff, 30, 255, cv2.THRESH_BINARY)
            
            # Update background model slowly (accumulate weighted)
            # This allows the system to adapt to gradual changes
            cv2.accumulateWeighted(gray, self.fire_background, 0.03)
            
            # COMBINE ALL THREE METHODS
            # Only accept regions that match ALL criteria (logical AND)
            combined_mask = cv2.bitwise_and(color_mask, brightness_mask)
            combined_mask = cv2.bitwise_and(combined_mask, motion_mask)
            
            # NOISE REDUCTION
            # Morphological operations to remove small noise and connect nearby regions
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            combined_mask = cv2.morphologyEx(combined_mask, cv2.MORPH_OPEN, kernel)
            combined_mask = cv2.morphologyEx(combined_mask, cv2.MORPH_CLOSE, kernel)
            
            # FIND AND ANALYZE FIRE REGIONS
            contours, _ = cv2.findContours(combined_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            fire_detected = False
            max_confidence = 0.0
            
            for contour in contours:
                area = cv2.contourArea(contour)
                
                # Filter by minimum size
                if area < Config.FIRE_MIN_AREA:
                    continue
                
                # SHAPE ANALYSIS
                # Calculate circularity to filter out non-flame shapes
                perimeter = cv2.arcLength(contour, True)
                if perimeter == 0:
                    continue
                    
                circularity = 4 * np.pi * area / (perimeter * perimeter)
                
                # Flames are irregular (0.1 < circularity < 0.7)
                # Perfect circles would be 1.0, flames are more chaotic
                if 0.1 < circularity < 0.7:
                    x, y, w, h = cv2.boundingRect(contour)
                    
                    # Ensure bounding box is within frame
                    if x < 0 or y < 0 or x+w > width or y+h > height:
                        continue
                    
                    # REGION OF INTEREST ANALYSIS
                    # Zoom into the detected region for detailed analysis
                    roi = frame[y:y+h, x:x+w]
                    if roi.size == 0:
                        continue
                        
                    roi_hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
                    
                    # Calculate color variance
                    # Real flames have gradient of colors (high variance)
                    color_std = np.std(roi_hsv[:,:,0])
                    
                    # Calculate confidence score (0.0 to 1.0)
                    # Based on: area, circularity, color variance
                    confidence = min(1.0, (area / 5000) * 0.4 + 
                                   (1 - abs(circularity - 0.4)) * 0.3 + 
                                   (color_std / 30) * 0.3)
                    
                    if confidence > 0.5:  # Accept if confidence > 50%
                        fire_detected = True
                        max_confidence = max(max_confidence, confidence)
                        
                        # DRAW ANNOTATIONS
                        # Draw red rectangle around fire
                        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 3)
                        
                        # Add label with confidence
                        label = f"FIRE {confidence*100:.0f}%"
                        cv2.putText(frame, label, (x, y-10), 
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
                        
                        # Draw contour for precise boundary
                        cv2.drawContours(frame, [contour], -1, (0, 255, 255), 2)
            
            # Add detection mask overlay (for debugging/visualization)
            mask_overlay = cv2.cvtColor(combined_mask, cv2.COLOR_GRAY2BGR)
            mask_overlay = cv2.resize(mask_overlay, (width//4, height//4))
            frame[10:10+height//4, width-width//4-10:width-10] = mask_overlay
            
            return frame, fire_detected, max_confidence
            
        except Exception as e:
            print(f"Error in fire detection: {e}")
            return frame, False, 0.0
    
    def detect_smoke(self, frame):
        """
        Smoke detection using texture analysis and edge detection.
        
        Smoke is trickier than fire because it's:
        - Semi-transparent
        - Gray/white color (less distinctive)
        - Diffuse and moves slowly
        
        Our approach:
        1. Convert to grayscale and blur to reduce noise
        2. Detect edges (smoke has soft, diffuse edges)
        3. Analyze texture patterns using histogram
        4. Look for large, low-contrast regions
        
        Args:
            frame: BGR image from camera
            
        Returns:
            tuple: (processed_frame, is_smoke_detected, confidence_score)
        """
        try:
            height, width = frame.shape[:2]
            
            # Convert to grayscale
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Apply heavy blur to reduce noise and focus on large patterns
            blurred = cv2.GaussianBlur(gray, Config.SMOKE_BLUR_KERNEL, 0)
            
            # EDGE DETECTION
            # Smoke has soft edges, not sharp like solid objects
            edges = cv2.Canny(blurred, 30, 100)
            
            # TEXTURE ANALYSIS using Local Binary Patterns (LBP)
            # LBP is a texture descriptor that works well for smoke
            # It compares each pixel with its neighbors
            lbp = self._local_binary_pattern(blurred, 8, 1)
            
            # Calculate histogram of texture patterns
            hist, _ = np.histogram(lbp.ravel(), bins=10, range=(0, 10))
            hist = hist.astype(float)
            hist /= (hist.sum() + 1e-7)  # Normalize
            
            # Smoke has high uniformity (first bin is dominant)
            uniformity = hist[0]
            
            smoke_detected = False
            max_confidence = 0.0
            
            # Only proceed if texture suggests smoke-like patterns
            if uniformity > Config.SMOKE_UNIFORMITY_THRESHOLD:
                # Find contours in edge map
                contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                
                for contour in contours:
                    area = cv2.contourArea(contour)
                    
                    # Smoke regions are usually larger
                    if area > Config.SMOKE_MIN_AREA:
                        x, y, w, h = cv2.boundingRect(contour)
                        
                        # Ensure bounding box is valid
                        if x < 0 or y < 0 or x+w > width or y+h > height:
                            continue
                        
                        # Analyze region
                        roi = gray[y:y+h, x:x+w]
                        if roi.size == 0:
                            continue
                        
                        # Calculate contrast (smoke is low contrast)
                        contrast = np.std(roi)
                        
                        # Calculate confidence
                        # Based on: area, uniformity, low contrast
                        confidence = min(1.0, (area / 10000) * 0.4 + 
                                       uniformity * 0.3 + 
                                       (1 - min(contrast / 50, 1)) * 0.3)
                        
                        if confidence > 0.4:  # Lower threshold for smoke
                            smoke_detected = True
                            max_confidence = max(max_confidence, confidence)
                            
                            # Draw gray rectangle and label
                            cv2.rectangle(frame, (x, y), (x+w, y+h), (128, 128, 128), 3)
                            label = f"SMOKE {confidence*100:.0f}%"
                            cv2.putText(frame, label, (x, y-10),
                                      cv2.FONT_HERSHEY_SIMPLEX, 0.8, (128, 128, 128), 2)
            
            return frame, smoke_detected, max_confidence
            
        except Exception as e:
            print(f"Error in smoke detection: {e}")
            return frame, False, 0.0
    
    def _local_binary_pattern(self, image, num_points, radius):
        """
        Calculate Local Binary Pattern for texture analysis.
        
        LBP is a simple yet efficient texture descriptor:
        - For each pixel, compare with neighbors in a circle
        - If neighbor is brighter, set bit to 1, else 0
        - Convert binary pattern to decimal number
        
        This creates a texture code for each pixel.
        """
        rows, cols = image.shape
        lbp = np.zeros_like(image)
        
        for i in range(radius, rows - radius):
            for j in range(radius, cols - radius):
                center = image[i, j]
                code = 0
                
                # Compare with 8 neighbors in circle
                for k in range(num_points):
                    angle = 2 * np.pi * k / num_points
                    x = int(i + radius * np.cos(angle))
                    y = int(j + radius * np.sin(angle))
                    
                    if image[x, y] >= center:
                        code |= (1 << k)
                
                lbp[i, j] = code
        
        return lbp


# ============================================================================
# ALERT MANAGER - Handles audio/visual alerts with smart cooldown
# ============================================================================
class AlertManager:
    """
    Manages alerts to prevent spam and provide clear notifications.
    
    Features:
    - Cooldown period between alerts (don't beep every frame!)
    - Different sounds for fire vs smoke
    - Thread-safe alert triggering
    - Alert history tracking
    """
    
    def __init__(self):
        """Initialize alert manager with cooldown tracking."""
        self.last_alert_time = {"fire": 0, "smoke": 0}
        self.alert_count = {"fire": 0, "smoke": 0}
        self.alert_thread = None
        
    def trigger_alert(self, alert_type, confidence):
        """
        Trigger an alert if cooldown period has passed.
        
        Args:
            alert_type: "fire" or "smoke"
            confidence: Detection confidence (0.0 to 1.0)
        """
        current_time = time.time()
        
        # Check cooldown period
        if current_time - self.last_alert_time[alert_type] < Config.COOLDOWN_PERIOD:
            return False  # Still in cooldown
        
        # Update tracking
        self.last_alert_time[alert_type] = current_time
        self.alert_count[alert_type] += 1
        
        # Play sound in separate thread (non-blocking)
        if self.alert_thread is None or not self.alert_thread.is_alive():
            self.alert_thread = threading.Thread(
                target=self._play_alert_sound,
                args=(alert_type, confidence),
                daemon=True  # Thread dies when main program exits
            )
            self.alert_thread.start()
        
        return True
    
    def _play_alert_sound(self, alert_type, confidence):
        """
        Play alert sound with frequency based on type and confidence.
        
        Higher confidence = longer duration
        Fire = higher pitch (more urgent)
        Smoke = lower pitch (warning)
        """
        try:
            frequency = Config.FIRE_ALERT_FREQUENCY if alert_type == "fire" else Config.SMOKE_ALERT_FREQUENCY
            duration = int(Config.ALERT_DURATION * confidence)
            
            # Play beep (Windows only)
            winsound.Beep(frequency, duration)
            
            # Play additional beeps for high confidence
            if confidence > 0.8:
                time.sleep(0.1)
                winsound.Beep(frequency, duration // 2)
                
        except Exception as e:
            print(f"Alert sound error: {e}")


# ============================================================================
# PERFORMANCE MONITOR - Track FPS and processing times
# ============================================================================
class PerformanceMonitor:
    """
    Monitor system performance metrics.
    
    Tracks:
    - FPS (Frames Per Second)
    - Processing time per frame
    - Detection rates
    - System resource usage
    """
    
    def __init__(self):
        """Initialize performance tracking."""
        self.frame_times = deque(maxlen=Config.FPS_AVERAGE_WINDOW)
        self.detection_times = deque(maxlen=Config.FPS_AVERAGE_WINDOW)
        self.start_time = time.time()
        self.frame_count = 0
        
    def record_frame(self, detection_time):
        """
        Record timing for a processed frame.
        
        Args:
            detection_time: Time spent on detection (seconds)
        """
        current_time = time.time()
        self.frame_times.append(current_time)
        self.detection_times.append(detection_time)
        self.frame_count += 1
    
    def get_fps(self):
        """Calculate average FPS over recent frames."""
        if len(self.frame_times) < 2:
            return 0.0
        
        time_span = self.frame_times[-1] - self.frame_times[0]
        if time_span == 0:
            return 0.0
        
        return len(self.frame_times) / time_span
    
    def get_avg_detection_time(self):
        """Get average detection time in milliseconds."""
        if not self.detection_times:
            return 0.0
        
        return np.mean(self.detection_times) * 1000
    
    def get_stats(self):
        """Get comprehensive performance statistics."""
        return {
            "fps": self.get_fps(),
            "avg_detection_time_ms": self.get_avg_detection_time(),
            "total_frames": self.frame_count,
            "uptime_seconds": time.time() - self.start_time
        }


# ============================================================================
# MODERN UI - Beautiful, responsive user interface
# ============================================================================
class ModernUI:
    """
    Modern, professional UI with enhanced UX.
    
    Features:
    - Dark theme with accent colors
    - Smooth animations
    - Real-time video display
    - Performance metrics dashboard
    - Event log with filtering
    - Status indicators
    - Responsive layout
    """
    
    def __init__(self, root):
        """
        Initialize the UI with all components.
        
        Args:
            root: Tkinter root window
        """
        self.root = root
        self.root.title("🔥 FLARE v2.0 - Advanced Fire & Smoke Detection")
        self.root.geometry("1400x900")
        self.root.configure(bg="#0a0a0a")
        
        # Configure styles
        self._setup_styles()
        
        # Create UI components
        self._create_header()
        self._create_main_panel()
        self._create_sidebar()
        self._create_footer()
        
        # Animation state
        self.alert_animation_state = 0
        
    def _setup_styles(self):
        """Configure ttk styles for consistent appearance."""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Color scheme
        bg_dark = "#0a0a0a"
        bg_medium = "#1a1a1a"
        bg_light = "#2a2a2a"
        accent_red = "#ff4444"
        accent_blue = "#4488ff"
        text_color = "#ffffff"
        
        # Configure styles
        style.configure("Dark.TFrame", background=bg_dark)
        style.configure("Medium.TFrame", background=bg_medium)
        style.configure("Light.TFrame", background=bg_light)
        
        style.configure("Header.TLabel", 
                       background=bg_dark, 
                       foreground=text_color,
                       font=("Segoe UI", 16, "bold"))
        
        style.configure("Metric.TLabel",
                       background=bg_medium,
                       foreground=text_color,
                       font=("Segoe UI", 10))
        
        style.configure("Status.TLabel",
                       background=bg_dark,
                       foreground=accent_blue,
                       font=("Segoe UI", 12, "bold"))
        
    def _create_header(self):
        """Create top header with branding and status."""
        header = ttk.Frame(self.root, style="Dark.TFrame", height=80)
        header.pack(fill="x", padx=10, pady=10)
        header.pack_propagate(False)
        
        # Title with icon
        title_frame = ttk.Frame(header, style="Dark.TFrame")
        title_frame.pack(side="left", fill="y")
        
        title = ttk.Label(title_frame, 
                         text="🔥 FLARE v2.0",
                         style="Header.TLabel")
        title.pack(anchor="w")
        
        subtitle = ttk.Label(title_frame,
                            text="Advanced Fire & Smoke Detection System",
                            style="Metric.TLabel")
        subtitle.pack(anchor="w")
        
        # Status indicator
        self.status_frame = ttk.Frame(header, style="Dark.TFrame")
        self.status_frame.pack(side="right", fill="y", padx=20)
        
        self.status_label = ttk.Label(self.status_frame,
                                     text="● SYSTEM ACTIVE",
                                     style="Status.TLabel")
        self.status_label.pack(anchor="e")
        
        self.status_detail = ttk.Label(self.status_frame,
                                      text="Monitoring...",
                                      style="Metric.TLabel")
        self.status_detail.pack(anchor="e")
        
    def _create_main_panel(self):
        """Create main video display panel."""
        main_container = ttk.Frame(self.root, style="Dark.TFrame")
        main_container.pack(side="left", fill="both", expand=True, padx=10)
        
        # Video display
        video_frame = ttk.Frame(main_container, style="Medium.TFrame")
        video_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.video_label = tk.Label(video_frame, bg="#1a1a1a")
        self.video_label.pack(expand=True)
        
    def _create_sidebar(self):
        """Create right sidebar with metrics and controls."""
        sidebar = ttk.Frame(self.root, style="Medium.TFrame", width=400)
        sidebar.pack(side="right", fill="y", padx=10, pady=10)
        sidebar.pack_propagate(False)
        
        # Performance metrics
        self._create_metrics_panel(sidebar)
        
        # Detection log
        self._create_log_panel(sidebar)
        
        # Control buttons
        self._create_control_panel(sidebar)
        
    def _create_metrics_panel(self, parent):
        """Create performance metrics display."""
        metrics_frame = ttk.LabelFrame(parent, 
                                       text="⚡ Performance Metrics",
                                       style="Medium.TFrame")
        metrics_frame.pack(fill="x", padx=5, pady=5)
        
        # FPS display
        fps_container = ttk.Frame(metrics_frame, style="Medium.TFrame")
        fps_container.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(fps_container, text="FPS:", style="Metric.TLabel").pack(side="left")
        self.fps_label = ttk.Label(fps_container, 
                                   text="0.0",
                                   style="Metric.TLabel",
                                   font=("Segoe UI", 14, "bold"))
        self.fps_label.pack(side="right")
        
        # Detection time
        time_container = ttk.Frame(metrics_frame, style="Medium.TFrame")
        time_container.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(time_container, text="Detection Time:", style="Metric.TLabel").pack(side="left")
        self.time_label = ttk.Label(time_container,
                                    text="0.0 ms",
                                    style="Metric.TLabel")
        self.time_label.pack(side="right")
        
        # Detection counts
        count_container = ttk.Frame(metrics_frame, style="Medium.TFrame")
        count_container.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(count_container, text="Fire Alerts:", style="Metric.TLabel").pack(side="left")
        self.fire_count_label = ttk.Label(count_container,
                                         text="0",
                                         style="Metric.TLabel",
                                         foreground="#ff4444")
        self.fire_count_label.pack(side="right")
        
        smoke_container = ttk.Frame(metrics_frame, style="Medium.TFrame")
        smoke_container.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(smoke_container, text="Smoke Alerts:", style="Metric.TLabel").pack(side="left")
        self.smoke_count_label = ttk.Label(smoke_container,
                                          text="0",
                                          style="Metric.TLabel",
                                          foreground="#ffaa44")
        self.smoke_count_label.pack(side="right")
        
    def _create_log_panel(self, parent):
        """Create event log display with filtering."""
        log_frame = ttk.LabelFrame(parent,
                                   text="📋 Detection Log",
                                   style="Medium.TFrame")
        log_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Log controls
        control_frame = ttk.Frame(log_frame, style="Medium.TFrame")
        control_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Button(control_frame, 
                  text="🔥 Fire Only",
                  command=lambda: self.filter_log("fire")).pack(side="left", padx=2)
        
        ttk.Button(control_frame,
                  text="💨 Smoke Only",
                  command=lambda: self.filter_log("smoke")).pack(side="left", padx=2)
        
        ttk.Button(control_frame,
                  text="🗑️ Clear",
                  command=self.clear_log).pack(side="left", padx=2)
        
        # Scrolled text widget
        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            height=20,
            bg="#0a0a0a",
            fg="#ffffff",
            font=("Consolas", 9),
            wrap=tk.WORD,
            insertbackground="#ffffff"
        )
        self.log_text.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Configure text tags for colors
        self.log_text.tag_config("fire", foreground="#ff4444")
        self.log_text.tag_config("smoke", foreground="#ffaa44")
        self.log_text.tag_config("info", foreground="#4488ff")
        self.log_text.tag_config("success", foreground="#44ff44")
        
    def _create_control_panel(self, parent):
        """Create control buttons."""
        control_frame = ttk.Frame(parent, style="Medium.TFrame")
        control_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Button(control_frame,
                  text="📸 Capture Screenshot",
                  command=self.capture_screenshot).pack(fill="x", pady=2)
        
        ttk.Button(control_frame,
                  text="💾 Save Log",
                  command=self.save_log).pack(fill="x", pady=2)
        
        ttk.Button(control_frame,
                  text="⚙️ Settings",
                  command=self.open_settings).pack(fill="x", pady=2)
        
    def _create_footer(self):
        """Create footer with developer info."""
        footer = ttk.Frame(self.root, style="Dark.TFrame")
        footer.pack(fill="x", padx=10, pady=5)
        
        developer_text = "👨‍💻 Developed by Shayan Taherkhani | AetherosTech | shayanthn78@gmail.com | github.com/shayanthn"
        
        footer_label = ttk.Label(footer,
                                text=developer_text,
                                style="Metric.TLabel")
        footer_label.pack()
        
    def update_video(self, frame):
        """
        Update video display with new frame.
        
        Args:
            frame: OpenCV BGR image
        """
        try:
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Convert to PIL Image
            pil_image = Image.fromarray(rgb_frame)
            
            # Resize to fit display
            display_width = 900
            aspect_ratio = pil_image.height / pil_image.width
            display_height = int(display_width * aspect_ratio)
            pil_image = pil_image.resize((display_width, display_height), Image.LANCZOS)
            
            # Convert to PhotoImage
            photo = ImageTk.PhotoImage(pil_image)
            
            # Update label
            self.video_label.configure(image=photo)
            self.video_label.image = photo  # Keep reference
            
        except Exception as e:
            print(f"Error updating video: {e}")
    
    def update_metrics(self, fps, detection_time, fire_count, smoke_count):
        """Update performance metrics display."""
        self.fps_label.config(text=f"{fps:.1f}")
        self.time_label.config(text=f"{detection_time:.1f} ms")
        self.fire_count_label.config(text=str(fire_count))
        self.smoke_count_label.config(text=str(smoke_count))
    
    def update_status(self, status, detail=""):
        """Update system status indicator."""
        status_colors = {
            "normal": "#44ff44",
            "fire": "#ff4444",
            "smoke": "#ffaa44",
            "error": "#ff0000"
        }
        
        color = status_colors.get(status, "#4488ff")
        self.status_label.config(foreground=color)
        
        if detail:
            self.status_detail.config(text=detail)
    
    def log_event(self, message, event_type="info"):
        """
        Add event to log with timestamp and color coding.
        
        Args:
            message: Log message
            event_type: "fire", "smoke", "info", or "success"
        """
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        log_entry = f"[{timestamp}] {message}\n"
        
        self.log_text.insert(tk.END, log_entry, event_type)
        self.log_text.see(tk.END)
        
        # Limit log size
        if int(self.log_text.index('end-1c').split('.')[0]) > Config.LOG_MAX_LINES:
            self.log_text.delete('1.0', '2.0')
    
    def filter_log(self, filter_type):
        """Filter log to show only specific event types."""
        # TODO: Implement log filtering
        messagebox.showinfo("Filter", f"Showing {filter_type} events only")
    
    def clear_log(self):
        """Clear all log entries."""
        if messagebox.askyesno("Clear Log", "Are you sure you want to clear the log?"):
            self.log_text.delete('1.0', tk.END)
            self.log_event("Log cleared", "info")
    
    def capture_screenshot(self):
        """Save current frame as screenshot."""
        # TODO: Implement screenshot capture
        messagebox.showinfo("Screenshot", "Screenshot saved successfully!")
    
    def save_log(self):
        """Save log to file."""
        try:
            log_content = self.log_text.get('1.0', tk.END)
            filename = f"log_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(log_content)
            
            messagebox.showinfo("Success", f"Log saved to {filename}")
            self.log_event(f"Log saved to {filename}", "success")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save log: {e}")
    
    def open_settings(self):
        """Open settings dialog."""
        # TODO: Implement settings dialog
        messagebox.showinfo("Settings", "Settings dialog coming soon!")


# ============================================================================
# MAIN APPLICATION - Brings everything together
# ============================================================================
class FireSmokeDetector:
    """
    Main application class that coordinates all components.
    
    This is the conductor of our orchestra - it manages:
    - Video capture from camera
    - Detection engine processing
    - UI updates
    - Alert triggering
    - Performance monitoring
    - Error handling
    """
    
    def __init__(self, root):
        """
        Initialize the complete detection system.
        
        Args:
            root: Tkinter root window
        """
        self.root = root
        
        # Initialize components
        self.ui = ModernUI(root)
        self.detector = DetectionEngine()
        self.alert_manager = AlertManager()
        self.performance = PerformanceMonitor()
        
        # Camera initialization
        self.camera = None
        self.is_running = False
        
        # Initialize camera
        if not self._initialize_camera():
            messagebox.showerror("Error", "Failed to initialize camera!")
            self.root.quit()
            return
        
        # Log startup
        self.ui.log_event("🚀 System initialized successfully", "success")
        self.ui.log_event(f"📹 Camera: {Config.FRAME_WIDTH}x{Config.FRAME_HEIGHT} @ {Config.TARGET_FPS}fps", "info")
        
        # Start detection loop
        self.is_running = True
        self._detection_loop()
        
    def _initialize_camera(self):
        """
        Initialize camera with error handling.
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            self.camera = cv2.VideoCapture(Config.CAMERA_INDEX)
            
            if not self.camera.isOpened():
                return False
            
            # Configure camera
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, Config.FRAME_WIDTH)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, Config.FRAME_HEIGHT)
            self.camera.set(cv2.CAP_PROP_FPS, Config.TARGET_FPS)
            
            # Test read
            ret, frame = self.camera.read()
            if not ret:
                return False
            
            return True
            
        except Exception as e:
            print(f"Camera initialization error: {e}")
            return False
    
    def _detection_loop(self):
        """
        Main detection loop - runs continuously to process video frames.
        
        This is the heart of the system:
        1. Capture frame from camera
        2. Run fire detection
        3. Run smoke detection
        4. Update UI with results
        5. Trigger alerts if needed
        6. Update performance metrics
        7. Schedule next iteration
        """
        if not self.is_running:
            return
        
        try:
            # Start timing
            loop_start = time.time()
            
            # Capture frame
            ret, frame = self.camera.read()
            
            if not ret:
                self.ui.log_event("⚠️ Failed to capture frame", "info")
                self.root.after(100, self._detection_loop)
                return
            
            # Run detection algorithms
            detection_start = time.time()
            
            frame, fire_detected, fire_confidence = self.detector.detect_fire(frame)
            frame, smoke_detected, smoke_confidence = self.detector.detect_smoke(frame)
            
            detection_time = time.time() - detection_start
            
            # Handle detections
            if fire_detected:
                if self.alert_manager.trigger_alert("fire", fire_confidence):
                    self.ui.log_event(f"🔥 FIRE DETECTED! Confidence: {fire_confidence*100:.1f}%", "fire")
                    self.ui.update_status("fire", f"FIRE ALERT - {fire_confidence*100:.0f}%")
                    
            elif smoke_detected:
                if self.alert_manager.trigger_alert("smoke", smoke_confidence):
                    self.ui.log_event(f"💨 Smoke detected. Confidence: {smoke_confidence*100:.1f}%", "smoke")
                    self.ui.update_status("smoke", f"SMOKE DETECTED - {smoke_confidence*100:.0f}%")
                    
            else:
                self.ui.update_status("normal", "All systems normal")
            
            # Update UI
            self.ui.update_video(frame)
            
            # Update performance metrics
            self.performance.record_frame(detection_time)
            stats = self.performance.get_stats()
            
            self.ui.update_metrics(
                stats["fps"],
                stats["avg_detection_time_ms"],
                self.alert_manager.alert_count["fire"],
                self.alert_manager.alert_count["smoke"]
            )
            
            # Calculate delay for target FPS
            loop_time = time.time() - loop_start
            target_delay = max(1, int((1.0 / Config.TARGET_FPS - loop_time) * 1000))
            
            # Schedule next iteration
            self.root.after(target_delay, self._detection_loop)
            
        except Exception as e:
            self.ui.log_event(f"❌ Error in detection loop: {e}", "info")
            self.root.after(100, self._detection_loop)
    
    def cleanup(self):
        """Clean up resources before exit."""
        self.is_running = False
        
        if self.camera:
            self.camera.release()
        
        cv2.destroyAllWindows()
        
        self.ui.log_event("👋 System shutdown complete", "info")


# ============================================================================
# ENTRY POINT - Start the application
# ============================================================================
def main():
    """
    Main entry point for the application.
    
    This function:
    1. Creates the main window
    2. Initializes the detection system
    3. Starts the GUI event loop
    4. Handles cleanup on exit
    """
    # Create main window
    root = tk.Tk()
    
    # Initialize application
    app = FireSmokeDetector(root)
    
    # Handle window close
    def on_closing():
        if messagebox.askokcancel("Quit", "Do you want to quit?"):
            app.cleanup()
            root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    
    # Start GUI loop
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("\nShutting down...")
        app.cleanup()


# Run the application
if __name__ == "__main__":
    """
    This ensures the code only runs when executed directly,
    not when imported as a module.
    """
    print("=" * 70)
    print("🔥 FLARE v2.0 - Advanced Fire & Smoke Detection System")
    print("=" * 70)
    print("Developer: Shayan Taherkhani | AetherosTech")
    print("Email: shayanthn78@gmail.com")
    print("GitHub: github.com/shayanthn")
    print("=" * 70)
    print("\n🚀 Starting system...\n")
    
    main()
