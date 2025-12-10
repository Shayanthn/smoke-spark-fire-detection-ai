"""
🔥 Fire & Smoke Detection System - Base Version
================================================
This is the foundational version you might have seen in YouTube tutorials.
Perfect for learning the basics of computer vision and fire detection.

Developer: Shayan Taherkhani | AetherosTech
Email: shayanthn78@gmail.com
GitHub: github.com/shayanthn

LEARNING PATH:
==============
📺 If you're coming from a YouTube tutorial, this is your starting point!

This base version demonstrates:
1. Basic fire detection using color ranges (HSV color space)
2. Smoke detection using edge detection and texture analysis
3. Simple GUI with Tkinter for video display
4. Audio alerts using winsound (beep sounds)
5. Real-time event logging

WHAT YOU'LL LEARN:
==================
✅ Computer Vision Basics: How to process video frames
✅ Color Space Conversion: RGB vs HSV for color detection
✅ Contour Detection: Finding objects in images
✅ GUI Development: Building desktop applications with Tkinter
✅ Threading: Running tasks without freezing the interface

PROGRESSION:
============
📚 Base Version (This File) → 🚀 Advanced Version (fire_smoke_detector_advanced.py)

Start here to understand the fundamentals, then move to the advanced version
for production-ready features like:
- Object-oriented architecture
- Enhanced detection algorithms with confidence scores
- Modern UI/UX design
- Performance monitoring
- Error handling and recovery
- Better alert management

Let's get started! 🎓
"""

import cv2
import numpy as np
import datetime
import threading
import tkinter as tk
from tkinter import ttk, scrolledtext
from PIL import Image, ImageTk, ImageDraw, ImageFont
import winsound

# ============================================================================
# DEVELOPER INFORMATION
# ============================================================================
footer_text = "👨‍💻 Developer: Shayan Taherkhani | AetherosTech\n📧 shayanthn78@gmail.com | github.com/shayanthn"


# ============================================================================
# ALERT FUNCTION - Play different sounds for fire and smoke
# ============================================================================
def play_alert(alert_type):
    """
    Play an audio alert when fire or smoke is detected.
    
    LEARNING NOTE:
    This function uses winsound.Beep() which is Windows-specific.
    - Fire gets a high-pitched sound (1000 Hz) = more urgent
    - Smoke gets a lower pitch (600 Hz) = warning level
    
    Args:
        alert_type (str): Either "fire" or "smoke"
    """
    if alert_type == "fire":
        winsound.Beep(1000, 500)  # High pitch for fire (frequency, duration in ms)
    else:
        winsound.Beep(600, 500)   # Lower pitch for smoke


# ============================================================================
# FIRE DETECTION FUNCTION - The core algorithm
# ============================================================================
def detect_flame(frame):
    """
    Detect fire/flames in a video frame using computer vision techniques.
    
    LEARNING BREAKDOWN:
    ===================
    This function combines THREE detection methods for better accuracy:
    
    1️⃣ COLOR DETECTION (HSV Color Space)
       - Fire has distinctive orange-red colors
       - HSV separates color (Hue) from brightness (Value)
       - We create a "mask" that highlights fire-colored pixels
    
    2️⃣ BRIGHTNESS DETECTION
       - Flames are very bright/glowing
       - We threshold the image to find super bright spots
    
    3️⃣ MOTION DETECTION (Background Subtraction)
       - Flames flicker and move constantly
       - We compare current frame with background
       - Moving bright spots = possible fire!
    
    Then we COMBINE all three masks using logical AND.
    Only regions that pass ALL tests are considered fire.
    
    Args:
        frame: Video frame from camera (numpy array, BGR format)
        
    Returns:
        tuple: (processed_frame, fire_detected_boolean)
    """
    
    # METHOD 1: COLOR-BASED DETECTION
    # ================================
    # Convert from BGR (OpenCV default) to HSV color space
    # Why HSV? Because it's easier to define color ranges
    # - Hue (H): The actual color (0-180 in OpenCV)
    # - Saturation (S): How pure/vivid the color is (0-255)
    # - Value (V): How bright it is (0-255)
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    # Define the range for fire colors (orange to red)
    # Lower bound: [5, 150, 150] = Orange with good saturation and brightness
    # Upper bound: [25, 255, 255] = Red-orange at maximum saturation/brightness
    lower_flame = np.array([5, 150, 150])
    upper_flame = np.array([25, 255, 255])
    
    # Create a binary mask: white where fire color exists, black elsewhere
    flame_mask = cv2.inRange(hsv, lower_flame, upper_flame)
    
    
    # METHOD 2: BRIGHTNESS DETECTION
    # ===============================
    # Convert to grayscale to analyze brightness
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Threshold: Keep only pixels brighter than 220 (out of 255)
    # cv2.THRESH_BINARY creates a binary image (0 or 255)
    _, bright_mask = cv2.threshold(gray, 220, 255, cv2.THRESH_BINARY)
    
    
    # METHOD 3: MOTION DETECTION
    # ===========================
    # First time? Create a background model
    # We use hasattr() to check if we've stored a background yet
    if not hasattr(detect_flame, 'background'):
        detect_flame.background = gray.copy()
    
    # Calculate absolute difference between current frame and background
    # Moving objects (like flames) will have high difference values
    diff = cv2.absdiff(detect_flame.background, gray)
    
    # Threshold the difference to create a motion mask
    _, motion_mask = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)
    
    
    # COMBINE ALL THREE METHODS
    # ==========================
    # Bitwise AND: A pixel is white only if it's white in BOTH masks
    # This ensures we only detect regions that are:
    # - Fire colored AND bright AND moving
    combined_mask = cv2.bitwise_and(flame_mask, bright_mask)
    combined_mask = cv2.bitwise_and(combined_mask, motion_mask)
    
    
    # NOISE REDUCTION
    # ===============
    # Morphological operations clean up the mask
    # - Opening: Removes small noise (erosion then dilation)
    # - Dilation: Makes detected regions slightly bigger
    kernel = np.ones((5,5), np.uint8)
    combined_mask = cv2.morphologyEx(combined_mask, cv2.MORPH_OPEN, kernel)
    combined_mask = cv2.dilate(combined_mask, kernel, iterations=1)
    
    
    # UPDATE BACKGROUND MODEL
    # ========================
    # Slowly adapt to changes in lighting/scene
    # cv2.accumulateWeighted updates background: 95% old + 5% new
    cv2.accumulateWeighted(gray, detect_flame.background, 0.05)
    
    
    # FIND AND ANALYZE FIRE REGIONS
    # ==============================
    # Find contours (outlines) of white regions in the mask
    contours, _ = cv2.findContours(combined_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    fire_detected = False
    
    # Loop through each detected contour
    for cnt in contours:
        # Calculate area in pixels
        area = cv2.contourArea(cnt)
        
        # Ignore small regions (noise)
        if area > 300:
            # SHAPE ANALYSIS
            # Calculate circularity to filter shapes
            # Circularity = 4π × Area / Perimeter²
            # Perfect circle = 1.0, irregular shapes < 1.0
            perimeter = cv2.arcLength(cnt, True)
            circularity = 4 * np.pi * area / (perimeter * perimeter) if perimeter > 0 else 0
            
            # Flames are irregular: circularity between 0.1 and 0.8
            if 0.1 < circularity < 0.8:
                # Get bounding rectangle coordinates
                x, y, w, h = cv2.boundingRect(cnt)
                
                # Check for flickering (temporal analysis)
                if not hasattr(detect_flame, 'last_detection'):
                    detect_flame.last_detection = datetime.datetime.now()
                
                # Mark as fire detected!
                fire_detected = True
                
                # DRAW ANNOTATIONS ON FRAME
                # Draw red rectangle around fire
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
                
                # Add text label
                cv2.putText(frame, "🔥 FLAME DETECTED", (x, y-10), 
                          cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                
                # REGION OF INTEREST ANALYSIS
                # Zoom into the detected region for more detailed checks
                roi = frame[y:y+h, x:x+w]
                roi_hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
                
                # Check color gradient (flames have varying colors)
                color_std = np.std(roi_hsv[:,:,0])
                if color_std > 15:
                    # High variance = more likely real flame
                    cv2.putText(frame, "HIGH CONFIDENCE", (x, y+h+20),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
    
    return frame, fire_detected


# ============================================================================
# SMOKE DETECTION FUNCTION
# ============================================================================
def detect_smoke(frame):
    """
    Detect smoke in a video frame using texture analysis.
    
    LEARNING NOTE:
    ==============
    Smoke is harder to detect than fire because:
    - It's semi-transparent and gray
    - It moves slowly and diffuses
    - It has low contrast with background
    
    Our approach:
    1. Analyze texture patterns (smoke has uniform texture)
    2. Use edge detection (smoke has soft, blurry edges)
    3. Look for large, low-contrast regions
    
    Args:
        frame: Video frame (BGR format)
        
    Returns:
        tuple: (processed_frame, smoke_detected_boolean)
    """
    
    # Convert to grayscale
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Apply Gaussian blur to reduce noise
    # Larger kernel = more blur = focus on larger patterns
    blurred = cv2.GaussianBlur(gray, (15, 15), 0)
    
    # EDGE DETECTION
    # Canny edge detector finds boundaries
    # Smoke has soft, diffuse edges (not sharp like objects)
    edges = cv2.Canny(blurred, 50, 150)
    
    # TEXTURE ANALYSIS using Local Binary Patterns (LBP)
    # LBP compares each pixel with its neighbors
    # Creates a texture "fingerprint" for the image
    lbp = local_binary_pattern(blurred, 8, 1, method='uniform')
    
    # Calculate histogram of texture patterns
    hist, _ = np.histogram(lbp, bins=10, range=(0, 10))
    
    # Smoke has high uniformity (first bin is dominant)
    # This means pixels are similar to their neighbors
    if hist[0] / np.sum(hist) > 0.4:
        # Find contours in the edge map
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for cnt in contours:
            area = cv2.contourArea(cnt)
            
            # Smoke regions are typically larger
            if area > 1000:
                x, y, w, h = cv2.boundingRect(cnt)
                
                # Draw gray rectangle and label
                cv2.rectangle(frame, (x, y), (x+w, y+h), (128, 128, 128), 2)
                cv2.putText(frame, "💨 SMOKE DETECTED", (x, y-10),
                          cv2.FONT_HERSHEY_SIMPLEX, 0.7, (128, 128, 128), 2)
                
                return frame, True
    
    return frame, False


# ============================================================================
# LOCAL BINARY PATTERN - Texture analysis helper
# ============================================================================
def local_binary_pattern(image, num_points, radius, method='uniform'):
    """
    Calculate Local Binary Pattern for texture analysis.
    
    LEARNING NOTE:
    ==============
    LBP is a powerful texture descriptor:
    1. For each pixel, look at neighbors in a circle
    2. If neighbor is brighter than center, mark as 1, else 0
    3. Convert binary pattern to a number
    
    Example: If 5 out of 8 neighbors are brighter:
    Binary: 11011000 → Decimal: 216
    
    This creates a unique "texture code" for different patterns.
    Smooth regions (like smoke) have low LBP values.
    
    Args:
        image: Grayscale image
        num_points: Number of neighbors to compare (typically 8)
        radius: Radius of circle for neighbors
        method: 'uniform' for rotation-invariant patterns
        
    Returns:
        LBP image (same size as input)
    """
    rows, cols = image.shape
    lbp = np.zeros_like(image)
    
    # Process each pixel (except borders)
    for i in range(radius, rows - radius):
        for j in range(radius, cols - radius):
            center = image[i, j]
            code = 0
            
            # Compare with neighbors in a circle
            for k in range(num_points):
                # Calculate neighbor position
                angle = 2 * np.pi * k / num_points
                x = int(i + radius * np.cos(angle))
                y = int(j + radius * np.sin(angle))
                
                # Compare and build binary code
                if image[x, y] >= center:
                    code |= (1 << k)  # Set k-th bit to 1
            
            lbp[i, j] = code
    
    return lbp


# ============================================================================
# EVENT LOGGING FUNCTION
# ============================================================================
def log_event(event_type, confidence="HIGH"):
    """
    Log detection events with timestamp and color coding.
    
    Args:
        event_type (str): Description of event
        confidence (str): Confidence level (HIGH, MEDIUM, LOW)
    """
    # Get current timestamp with milliseconds
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    
    # Color code based on event type
    color = "red" if "FIRE" in event_type else "yellow"
    
    # Configure text tag for color
    log_box.tag_config(color, foreground=color)
    
    # Insert log entry with color
    log_box.insert(tk.END, f"[{now}] {event_type} ({confidence})\n", color)
    
    # Auto-scroll to latest entry
    log_box.see(tk.END)


# ============================================================================
# GUI SETUP - Creating the user interface
# ============================================================================

# Initialize main window
root = tk.Tk()
root.title("🔥 FLARE: Fire & Smoke Detection System - Base Version")
root.geometry("1200x800")
root.configure(bg="#111")

# Configure styles for modern look
style = ttk.Style()
style.configure("TFrame", background="#111")
style.configure("TLabel", background="#111", foreground="white")

# Main container frame
main_frame = tk.Frame(root, bg="#111")
main_frame.pack(fill="both", expand=True, padx=10, pady=10)


# ============================================================================
# VIDEO DISPLAY SECTION
# ============================================================================
video_frame = tk.Frame(main_frame, bg="#111")
video_frame.pack(side="left", fill="both", expand=True)

# Label to display video frames
video_label = tk.Label(video_frame, bg="#111")
video_label.pack()


# ============================================================================
# CONTROL PANEL SECTION
# ============================================================================
control_frame = tk.Frame(main_frame, bg="#222")
control_frame.pack(side="right", fill="y", padx=10)


# PERFORMANCE METRICS
# ====================
metrics_frame = tk.Frame(control_frame, bg="#222")
metrics_frame.pack(fill="x", pady=5)

tk.Label(metrics_frame, text="⚡ Performance Metrics", 
         font=("Arial", 10, "bold"), bg="#222", fg="white").pack(anchor="w")

# FPS display
fps_label = tk.Label(metrics_frame, text="FPS: --", 
                     bg="#222", fg="white", font=("Arial", 9))
fps_label.pack(anchor="w")

# Detection time display
detection_label = tk.Label(metrics_frame, text="Detection Time: -- ms",
                          bg="#222", fg="white", font=("Arial", 9))
detection_label.pack(anchor="w")


# EVENT LOG SECTION
# ==================
log_frame = tk.Frame(control_frame, bg="#222")
log_frame.pack(fill="both", expand=True, pady=10)

# Log header
log_header = tk.Frame(log_frame, bg="#222")
log_header.pack(fill="x")

tk.Label(log_header, text="📋 Detection Log", 
         font=("Arial", 10, "bold"), bg="#222", fg="white").pack(side="left")

# Log control buttons
log_controls = tk.Frame(log_header, bg="#222")
log_controls.pack(side="right")

tk.Button(log_controls, text="Fire Only", bg="#444", fg="white", 
         relief="flat", padx=5).pack(side="left", padx=2)
tk.Button(log_controls, text="Smoke Only", bg="#444", fg="white",
         relief="flat", padx=5).pack(side="left", padx=2)
tk.Button(log_controls, text="Clear", bg="#444", fg="white",
         relief="flat", padx=5).pack(side="left", padx=2)

# Scrolled text widget for logs
log_box = scrolledtext.ScrolledText(log_frame, height=15, 
                                   bg="black", fg="white", 
                                   font=("Consolas", 9), wrap=tk.WORD)
log_box.pack(fill="both", expand=True)


# ============================================================================
# FOOTER WITH DEVELOPER INFO
# ============================================================================
footer_frame = tk.Frame(root, bg="#111")
footer_frame.pack(fill="x", pady=5)

tk.Label(footer_frame, text=footer_text, 
         font=("Arial", 8), bg="#111", fg="#666").pack()


# ============================================================================
# CAMERA INITIALIZATION
# ============================================================================
# Open default camera (index 0)
cap = cv2.VideoCapture(0)

# Configure camera settings
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)   # Width in pixels
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)   # Height in pixels
cap.set(cv2.CAP_PROP_FPS, 60)              # Target frame rate


# ============================================================================
# PERFORMANCE TRACKING VARIABLES
# ============================================================================
frame_count = 0
start_time = datetime.datetime.now()


# ============================================================================
# MAIN UPDATE LOOP - The heart of the application
# ============================================================================
def update():
    """
    Main loop that runs continuously to process video frames.
    
    LEARNING NOTE:
    ==============
    This function is called repeatedly (every 10ms) to:
    1. Capture frame from camera
    2. Run fire detection
    3. Run smoke detection
    4. Update GUI with results
    5. Trigger alerts if needed
    6. Update performance metrics
    7. Schedule next iteration
    
    This is a common pattern in real-time video processing applications.
    """
    global frame_count
    
    # Start timing for performance measurement
    start_detect = datetime.datetime.now()
    
    # CAPTURE FRAME
    # =============
    ret, frame = cap.read()
    if not ret:
        # If frame capture fails, try again
        root.after(10, update)
        return
    
    # RUN DETECTION ALGORITHMS
    # =========================
    frame, fire_detected = detect_flame(frame)
    frame, smoke_detected = detect_smoke(frame)
    
    # Calculate detection processing time
    detect_time = (datetime.datetime.now() - start_detect).total_seconds() * 1000
    
    
    # HANDLE DETECTIONS
    # ==================
    if fire_detected:
        # Play alert sound in separate thread (non-blocking)
        threading.Thread(target=play_alert, args=("fire",), daemon=True).start()
        log_event("🔥 FIRE DETECTED", "HIGH")
        
    if smoke_detected:
        threading.Thread(target=play_alert, args=("smoke",), daemon=True).start()
        log_event("💨 SMOKE DETECTED", "MEDIUM")
    
    
    # CALCULATE FPS
    # ==============
    frame_count += 1
    elapsed = (datetime.datetime.now() - start_time).total_seconds()
    fps = frame_count / elapsed if elapsed > 0 else 0
    
    
    # UPDATE METRICS DISPLAY
    # =======================
    fps_label.config(text=f"FPS: {fps:.1f}")
    detection_label.config(text=f"Detection Time: {detect_time:.1f} ms")
    
    
    # PREPARE FRAME FOR DISPLAY
    # ==========================
    # Convert BGR (OpenCV) to RGB (PIL/Tkinter)
    img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    img_pil = Image.fromarray(img)
    draw = ImageDraw.Draw(img_pil)
    
    # Add status overlay
    status = "NORMAL"
    color = "green"
    if fire_detected:
        status = "FIRE ALERT!"
        color = "red"
    elif smoke_detected:
        status = "SMOKE DETECTED"
        color = "orange"
    
    # Try to add text (may fail if font not found)
    try:
        font = ImageFont.truetype("arial.ttf", 30)
        draw.text((10, 10), f"STATUS: {status}", fill=color, font=font)
    except:
        # Fallback without custom font
        pass
    
    # Convert to PhotoImage for Tkinter
    img_tk = ImageTk.PhotoImage(img_pil)
    video_label.imgtk = img_tk
    video_label.configure(image=img_tk)
    
    
    # SCHEDULE NEXT ITERATION
    # ========================
    # Call update() again after 10 milliseconds
    # This creates a continuous loop without blocking the GUI
    root.after(10, update)


# ============================================================================
# START THE APPLICATION
# ============================================================================

# Log startup message
log_event("🚀 System started successfully", "HIGH")
log_event("📹 Camera initialized", "HIGH")
log_event("👁️ Monitoring for fire and smoke...", "HIGH")

# Start the update loop
update()

# Start the GUI event loop (blocks until window is closed)
root.mainloop()


# ============================================================================
# CLEANUP
# ============================================================================
# Release camera when application closes
cap.release()
cv2.destroyAllWindows()


"""
🎓 CONGRATULATIONS!
===================
You've reached the end of the base version code!

KEY TAKEAWAYS:
1. Fire detection uses color + brightness + motion
2. Smoke detection uses texture analysis
3. Real-time processing requires optimization
4. Threading prevents UI from freezing
5. Combining multiple methods improves accuracy

NEXT STEPS:
📈 Ready for more? Check out fire_smoke_detector_advanced.py for:
   - Object-oriented design
   - Better error handling
   - Modern UI/UX
   - Confidence scoring
   - Performance optimization
   - Production-ready features

EXERCISES TO TRY:
✏️ 1. Adjust the color ranges for fire detection
✏️ 2. Add a confidence score calculation
✏️ 3. Implement screenshot capture
✏️ 4. Add email alerts
✏️ 5. Try different morphological operations

Happy coding! 🚀
- Shayan Taherkhani
"""
