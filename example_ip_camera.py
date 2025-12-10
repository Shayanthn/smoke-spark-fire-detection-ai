"""
Example: Using FLARE with IP Cameras (RTSP/HTTP Streams)
=========================================================

This example shows how to use FLARE with network cameras
instead of USB webcams.

Author: Shayan Taherkhani
Website: shayantaherkhani.ir
"""

import cv2
from fire_smoke_detector_advanced import FireSmokeDetector, Config
import tkinter as tk

# Example camera URLs (replace with your own)
CAMERA_URLS = {
    "rtsp": "rtsp://username:password@192.168.1.100:554/stream",
    "http": "http://192.168.1.101:8080/video",
    "mjpeg": "http://192.168.1.102/mjpg/video.mjpg"
}

class IPCameraDetector(FireSmokeDetector):
    """
    Extended detector class for IP cameras.
    """
    
    def __init__(self, root, camera_url):
        """
        Initialize detector with IP camera URL.
        
        Args:
            root: Tkinter root window
            camera_url: RTSP, HTTP, or MJPEG stream URL
        """
        self.camera_url = camera_url
        super().__init__(root)
    
    def _initialize_camera(self):
        """Override to use IP camera instead of USB camera."""
        try:
            print(f"Connecting to IP camera: {self.camera_url}")
            self.camera = cv2.VideoCapture(self.camera_url)
            
            if not self.camera.isOpened():
                print("Failed to connect to IP camera")
                return False
            
            # For IP cameras, we might not be able to set properties
            # Try anyway, but don't fail if it doesn't work
            try:
                self.camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Reduce latency
            except:
                pass
            
            # Test read
            ret, frame = self.camera.read()
            if not ret:
                print("Failed to read from IP camera")
                return False
            
            print(f"Successfully connected! Frame size: {frame.shape}")
            return True
            
        except Exception as e:
            print(f"Camera initialization error: {e}")
            return False


def main():
    """
    Main function to run IP camera detector.
    """
    print("=" * 70)
    print("🔥 FLARE with IP Camera Support")
    print("=" * 70)
    
    # Select your camera type
    # Change this to match your camera
    camera_url = CAMERA_URLS["rtsp"]
    
    # Or use a custom URL
    # camera_url = "rtsp://admin:password@192.168.1.64:554/Streaming/Channels/101"
    
    print(f"\nAttempting to connect to: {camera_url}")
    print("Make sure your camera is online and accessible!\n")
    
    # Create main window
    root = tk.Tk()
    
    # Initialize detector with IP camera
    app = IPCameraDetector(root, camera_url)
    
    # Handle window close
    def on_closing():
        if tk.messagebox.askokcancel("Quit", "Do you want to quit?"):
            app.cleanup()
            root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    
    # Start GUI loop
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("\nShutting down...")
        app.cleanup()


if __name__ == "__main__":
    main()
