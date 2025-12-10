# 🔥 FLARE Quick Start Guide

Welcome! This guide will get you up and running with FLARE in 5 minutes.

## 📋 What You Need

Before starting, make sure you have:
- ✅ Python 3.8 or newer installed
- ✅ A working webcam or camera
- ✅ Windows, Linux, or macOS

## 🚀 Installation Steps

### Step 1: Download FLARE

**Option A: Using Git (Recommended)**
```bash
git clone https://github.com/Shayanthn/smoke-spark-fire-detection-ai.git
cd smoke-spark-fire-detection-ai
```

**Option B: Download ZIP**
1. Go to [GitHub Repository](https://github.com/Shayanthn/smoke-spark-fire-detection-ai)
2. Click "Code" → "Download ZIP"
3. Extract the ZIP file
4. Open terminal/command prompt in the extracted folder

### Step 2: Create Virtual Environment (Optional but Recommended)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- OpenCV (computer vision library)
- NumPy (numerical computing)
- Pillow (image processing)
- Other required packages

### Step 4: Run FLARE

**For Learning (Base Version):**
```bash
python fire_smoke_detector_base.py
```

**For Production (Advanced Version):**
```bash
python fire_smoke_detector_advanced.py
```

## 🎮 Using FLARE

### Interface Overview

```
┌─────────────────────────────────────────────────────────┐
│  🔥 FLARE v2.0                         ● SYSTEM ACTIVE  │
├────────────────────────┬────────────────────────────────┤
│                        │  ⚡ Performance Metrics         │
│                        │  FPS: 30.5                     │
│    📹 Video Display    │  Detection Time: 45.2 ms       │
│                        │  Fire Alerts: 0                │
│   (Live Camera Feed)   │  Smoke Alerts: 0               │
│                        │                                │
│                        │  📋 Detection Log              │
│                        │  ┌──────────────────────────┐  │
│                        │  │ [timestamp] Events...    │  │
│                        │  │                          │  │
│                        │  └──────────────────────────┘  │
└────────────────────────┴────────────────────────────────┘
│  👨‍💻 Developer: Shayan Taherkhani | shayantaherkhani.ir  │
└─────────────────────────────────────────────────────────┘
```

### What Happens When Fire is Detected?

1. 🔴 **Visual Alert**: Red rectangle appears around fire
2. 🔊 **Audio Alert**: High-pitched beep sound plays
3. 📝 **Log Entry**: Event recorded with timestamp
4. 📊 **Confidence Score**: Shows detection reliability (0-100%)

### What Happens When Smoke is Detected?

1. ⚪ **Visual Alert**: Gray rectangle appears around smoke
2. 🔉 **Audio Alert**: Lower-pitched beep sound plays
3. 📝 **Log Entry**: Event recorded with timestamp
4. 📊 **Confidence Score**: Shows detection reliability

## ⚙️ Basic Configuration

### Change Camera Source

Open the script and modify:

```python
# Default: Built-in webcam (camera 0)
Config.CAMERA_INDEX = 0

# External webcam (camera 1)
Config.CAMERA_INDEX = 1

# IP Camera (RTSP stream)
cap = cv2.VideoCapture("rtsp://username:password@192.168.1.100:554/stream")
```

### Adjust Detection Sensitivity

```python
# Make fire detection MORE sensitive (detect smaller fires)
Config.FIRE_MIN_AREA = 100  # Lower value = more sensitive

# Make fire detection LESS sensitive (ignore small detections)
Config.FIRE_MIN_AREA = 500  # Higher value = less sensitive

# Adjust smoke sensitivity
Config.SMOKE_MIN_AREA = 500  # Adjust smoke detection threshold
```

### Change Alert Cooldown

```python
# Alert every 3 seconds (default)
Config.COOLDOWN_PERIOD = 3

# Alert more frequently (1 second)
Config.COOLDOWN_PERIOD = 1

# Alert less frequently (10 seconds)
Config.COOLDOWN_PERIOD = 10
```

## 🐛 Troubleshooting

### Problem: "Camera not found" error

**Solution:**
1. Check if your camera is connected
2. Try a different camera index (0, 1, 2, etc.)
3. Close other apps using the camera (Zoom, Skype, etc.)

```python
# Try different camera indices
Config.CAMERA_INDEX = 0  # Try 0
Config.CAMERA_INDEX = 1  # Try 1
```

### Problem: "Module not found" error

**Solution:**
Make sure all dependencies are installed:

```bash
pip install -r requirements.txt

# Or install individually
pip install opencv-python numpy pillow
```

### Problem: Low FPS / Slow performance

**Solution:**
1. Lower camera resolution:
```python
Config.FRAME_WIDTH = 640   # Instead of 1280
Config.FRAME_HEIGHT = 480  # Instead of 720
```

2. Reduce target FPS:
```python
Config.TARGET_FPS = 15  # Instead of 30
```

### Problem: Too many false alarms

**Solution:**
Increase detection thresholds:

```python
Config.FIRE_MIN_AREA = 400      # Larger minimum area
Config.SMOKE_MIN_AREA = 1200    # Larger minimum area
Config.COOLDOWN_PERIOD = 5      # Longer cooldown
```

### Problem: Missing real fires

**Solution:**
Decrease detection thresholds:

```python
Config.FIRE_MIN_AREA = 150      # Smaller minimum area
Config.FIRE_BRIGHTNESS_THRESHOLD = 200  # Lower brightness
```

## 📚 Next Steps

Now that you have FLARE running, check out:

1. **[Video Tutorials](https://youtube.com/@shayanthn)** - Learn how it works
2. **[Documentation](docs/)** - Deep dive into algorithms
3. **[Examples](examples/)** - See advanced usage examples
4. **[Contributing](CONTRIBUTING.md)** - Help improve FLARE

## 💡 Tips for Best Results

### Lighting Conditions
- ✅ Works best in normal indoor/outdoor lighting
- ⚠️ Very bright sunlight may cause false positives
- ⚠️ Very dark rooms may miss detections

### Camera Position
- ✅ Position camera to cover area you want to monitor
- ✅ Avoid pointing directly at lights or windows
- ✅ Keep camera stable (mounting recommended)

### Testing
1. **Test with lighter flame** - Hold a lighter in view
2. **Test with candle** - Light a candle
3. **Test with smoke** - Use incense or safe smoke source
4. **Check log** - Verify detections are recorded

### Safety Reminders
- ⚠️ **NEVER** start real fires to test the system
- ⚠️ Use safe fire sources (lighters, candles) only
- ⚠️ Keep fire extinguisher nearby when testing
- ⚠️ This is NOT a replacement for professional fire alarms

## 🎥 Video Tutorial

Watch the complete setup guide on YouTube:

[![FLARE Setup Tutorial](https://img.shields.io/badge/YouTube-Watch_Tutorial-red?style=for-the-badge&logo=youtube)](https://youtube.com/@shayanthn)

## ❓ Getting Help

Still stuck? We're here to help!

- 📧 **Email**: shayanthn78@gmail.com
- 🌐 **Website**: [shayantaherkhani.ir](https://shayantaherkhani.ir)
- 💬 **GitHub Issues**: [Ask a question](https://github.com/Shayanthn/smoke-spark-fire-detection-ai/issues)
- 🎥 **YouTube**: [youtube.com/@shayanthn](https://youtube.com/@shayanthn)

## ✅ Quick Checklist

Before asking for help, make sure you've:
- [ ] Installed Python 3.8+
- [ ] Installed all dependencies (`pip install -r requirements.txt`)
- [ ] Camera is connected and working
- [ ] No other apps are using the camera
- [ ] Tried both base and advanced versions
- [ ] Checked the troubleshooting section

## 🎉 Success!

If FLARE is running and detecting fire/smoke, congratulations! You're now ready to:

1. **Customize it** - Adjust settings for your needs
2. **Learn from it** - Read the code comments
3. **Extend it** - Add your own features
4. **Share it** - Star the repo and tell others!

---

**Made with ❤️ by [Shayan Taherkhani](https://shayantaherkhani.ir)**

[⬅️ Back to README](README.md) | [➡️ Advanced Documentation](docs/)
