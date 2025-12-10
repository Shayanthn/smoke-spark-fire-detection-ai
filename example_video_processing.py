"""
Example: Process Video Files for Fire/Smoke Detection
======================================================

This example shows how to use FLARE to process existing
video files instead of live camera feeds.

Author: Shayan Taherkhani
Website: shayantaherkhani.ir
"""

import cv2
import os
from fire_smoke_detector_advanced import DetectionEngine
import json
from datetime import datetime

def process_video_file(video_path, output_path=None, save_detections=True):
    """
    Process a video file and detect fire/smoke.
    
    Args:
        video_path: Path to input video file
        output_path: Path to save processed video (optional)
        save_detections: Whether to save detection timestamps
        
    Returns:
        dict: Statistics about detections
    """
    print(f"Processing video: {video_path}")
    
    # Initialize detector
    detector = DetectionEngine()
    
    # Open video
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error: Could not open video file {video_path}")
        return None
    
    # Get video properties
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    print(f"Video info: {width}x{height} @ {fps} FPS, {total_frames} frames")
    
    # Setup video writer if output path provided
    writer = None
    if output_path:
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    # Statistics
    stats = {
        "total_frames": total_frames,
        "fire_detections": [],
        "smoke_detections": [],
        "fire_count": 0,
        "smoke_count": 0
    }
    
    frame_num = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_num += 1
        timestamp = frame_num / fps
        
        # Process frame
        processed_frame, fire_detected, fire_conf = detector.detect_fire(frame)
        processed_frame, smoke_detected, smoke_conf = detector.detect_smoke(processed_frame)
        
        # Record detections
        if fire_detected:
            stats["fire_count"] += 1
            stats["fire_detections"].append({
                "frame": frame_num,
                "timestamp": timestamp,
                "confidence": fire_conf
            })
            print(f"🔥 Fire detected at {timestamp:.2f}s (confidence: {fire_conf:.2%})")
        
        if smoke_detected:
            stats["smoke_count"] += 1
            stats["smoke_detections"].append({
                "frame": frame_num,
                "timestamp": timestamp,
                "confidence": smoke_conf
            })
            print(f"💨 Smoke detected at {timestamp:.2f}s (confidence: {smoke_conf:.2%})")
        
        # Write processed frame
        if writer:
            writer.write(processed_frame)
        
        # Progress
        if frame_num % 30 == 0:
            progress = (frame_num / total_frames) * 100
            print(f"Progress: {progress:.1f}% ({frame_num}/{total_frames})")
    
    # Cleanup
    cap.release()
    if writer:
        writer.release()
    
    # Save detection report
    if save_detections:
        report_path = video_path.rsplit('.', 1)[0] + '_detections.json'
        with open(report_path, 'w') as f:
            json.dump(stats, f, indent=2)
        print(f"\n📄 Detection report saved: {report_path}")
    
    # Print summary
    print("\n" + "=" * 50)
    print("DETECTION SUMMARY")
    print("=" * 50)
    print(f"Total frames processed: {stats['total_frames']}")
    print(f"Fire detections: {stats['fire_count']}")
    print(f"Smoke detections: {stats['smoke_count']}")
    
    if stats['fire_detections']:
        print(f"\nFirst fire at: {stats['fire_detections'][0]['timestamp']:.2f}s")
        print(f"Last fire at: {stats['fire_detections'][-1]['timestamp']:.2f}s")
    
    if stats['smoke_detections']:
        print(f"\nFirst smoke at: {stats['smoke_detections'][0]['timestamp']:.2f}s")
        print(f"Last smoke at: {stats['smoke_detections'][-1]['timestamp']:.2f}s")
    
    print("=" * 50)
    
    return stats


def batch_process_videos(input_folder, output_folder=None):
    """
    Process all video files in a folder.
    
    Args:
        input_folder: Folder containing video files
        output_folder: Folder to save processed videos
    """
    # Supported video formats
    video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.flv']
    
    # Find all video files
    video_files = []
    for file in os.listdir(input_folder):
        if any(file.lower().endswith(ext) for ext in video_extensions):
            video_files.append(os.path.join(input_folder, file))
    
    print(f"Found {len(video_files)} video files")
    
    # Create output folder if needed
    if output_folder:
        os.makedirs(output_folder, exist_ok=True)
    
    # Process each video
    results = {}
    for i, video_path in enumerate(video_files, 1):
        print(f"\n{'=' * 70}")
        print(f"Processing video {i}/{len(video_files)}")
        print(f"{'=' * 70}\n")
        
        filename = os.path.basename(video_path)
        output_path = None
        
        if output_folder:
            output_path = os.path.join(output_folder, f"processed_{filename}")
        
        stats = process_video_file(video_path, output_path)
        results[filename] = stats
    
    # Save batch report
    if output_folder:
        report_path = os.path.join(output_folder, 'batch_report.json')
        with open(report_path, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"\n📊 Batch report saved: {report_path}")
    
    return results


def main():
    """
    Main function - example usage.
    """
    print("=" * 70)
    print("🔥 FLARE Video File Processor")
    print("=" * 70)
    
    # Example 1: Process single video
    print("\nExample 1: Process single video file")
    print("-" * 70)
    
    # Replace with your video path
    video_path = "test_video.mp4"
    output_path = "processed_video.mp4"
    
    if os.path.exists(video_path):
        process_video_file(video_path, output_path, save_detections=True)
    else:
        print(f"Video file not found: {video_path}")
    
    # Example 2: Batch process videos
    print("\n\nExample 2: Batch process folder")
    print("-" * 70)
    
    input_folder = "input_videos"
    output_folder = "output_videos"
    
    if os.path.exists(input_folder):
        batch_process_videos(input_folder, output_folder)
    else:
        print(f"Input folder not found: {input_folder}")
        print("Create the folder and add video files to process them!")


if __name__ == "__main__":
    main()
