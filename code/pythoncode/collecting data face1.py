import cv2
import numpy as np
import os
from datetime import datetime
import time

class FaceCapture:
    def __init__(self):
        # Initialize cascade classifier with fallback
        self.face_classifier = self.load_cascade_classifier()
        self.output_dir = 'captured_faces'
        self.create_output_directory()
        
        # Configuration
        self.max_captures = 100
        self.min_face_size = (100, 100)
        self.capture_interval = 0.5  # seconds between captures
        self.last_capture_time = 0
        
        # Statistics
        self.captured_count = 0
        self.faces_detected = 0
        
    def load_cascade_classifier(self):
        """Load cascade classifier with error handling"""
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        if not os.path.exists(cascade_path):
            raise FileNotFoundError(f"Haar cascade file not found at: {cascade_path}")
        
        classifier = cv2.CascadeClassifier(cascade_path)
        if classifier.empty():
            raise ValueError("Failed to load cascade classifier")
        
        print("Cascade classifier loaded successfully")
        return classifier

    def create_output_directory(self):
        """Create output directory with timestamp"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.output_dir = f"captured_faces_{timestamp}"
        
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            print(f"Created output directory: {self.output_dir}")

    def preprocess_frame(self, frame):
        """Preprocess frame for better face detection"""
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Apply histogram equalization for better contrast
        gray = cv2.equalizeHist(gray)
        
        return gray

    def detect_faces(self, frame):
        """Detect faces in frame with improved parameters"""
        gray = self.preprocess_frame(frame)
        
        faces = self.face_classifier.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=self.min_face_size,
            flags=cv2.CASCADE_SCALE_IMAGE
        )
        
        return faces, gray

    def extract_face(self, frame, face_coords):
        """Extract and preprocess face region"""
        x, y, w, h = face_coords
        
        # Add padding to face region
        padding = 20
        x1 = max(0, x - padding)
        y1 = max(0, y - padding)
        x2 = min(frame.shape[1], x + w + padding)
        y2 = min(frame.shape[0], y + h + padding)
        
        cropped_face = frame[y1:y2, x1:x2]
        
        # Resize to standard size
        cropped_face = cv2.resize(cropped_face, (200, 200))
        
        return cropped_face

    def save_face_image(self, face, count):
        """Save face image with metadata"""
        filename = f"face_{count:04d}.jpg"
        filepath = os.path.join(self.output_dir, filename)
        
        # Save image with optimal JPEG quality
        cv2.imwrite(filepath, face, [cv2.IMWRITE_JPEG_QUALITY, 95])
        
        return filepath

    def draw_detection_info(self, frame, faces, status):
        """Draw detection information on frame"""
        display_frame = frame.copy()
        
        # Draw rectangles around detected faces
        for (x, y, w, h) in faces:
            cv2.rectangle(display_frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(display_frame, 'Face', (x, y - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        
        # Display status information
        info_text = [
            f"Captured: {self.captured_count}/{self.max_captures}",
            f"Faces detected: {len(faces)}",
            f"Status: {status}",
            "Press 'Q' to quit, 'C' to capture manually"
        ]
        
        for i, text in enumerate(info_text):
            y_position = 30 + i * 25
            cv2.putText(display_frame, text, (10, y_position), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(display_frame, text, (10, y_position), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 1)
        
        return display_frame

    def can_capture(self):
        """Check if enough time has passed since last capture"""
        current_time = time.time()
        return current_time - self.last_capture_time >= self.capture_interval

    def run_capture(self):
        """Main face capture loop"""
        cap = cv2.VideoCapture(0)
        
        # Set camera resolution for better quality
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        cap.set(cv2.CAP_PROP_FPS, 30)
        
        if not cap.isOpened():
            print("Error: Could not open camera")
            return
        
        print("Face capture started. Press 'Q' to quit, 'C' to capture manually")
        
        try:
            while self.captured_count < self.max_captures:
                ret, frame = cap.read()
                if not ret:
                    print("Error: Could not read frame")
                    break
                
                # Detect faces
                faces, gray_frame = self.detect_faces(frame)
                status = "Ready"
                
                # Process faces if detected and capture interval allows
                if len(faces) > 0 and self.can_capture():
                    # Use the largest face (assuming it's the main subject)
                    largest_face = max(faces, key=lambda rect: rect[2] * rect[3])
                    face_img = self.extract_face(gray_frame, largest_face)
                    
                    # Save face image
                    filepath = self.save_face_image(face_img, self.captured_count + 1)
                    self.captured_count += 1
                    self.last_capture_time = time.time()
                    
                    status = f"Captured! {self.captured_count}/{self.max_captures}"
                    print(f"Saved: {filepath}")
                    
                    # Display captured face in separate window
                    cv2.imshow("Captured Face", face_img)
                
                # Draw detection information on frame
                display_frame = self.draw_detection_info(frame, faces, status)
                cv2.imshow("Face Capture", display_frame)
                
                # Handle key presses
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q') or key == ord('Q'):
                    break
                elif key == ord('c') or key == ord('C'):
                    # Manual capture
                    if len(faces) > 0:
                        largest_face = max(faces, key=lambda rect: rect[2] * rect[3])
                        face_img = self.extract_face(gray_frame, largest_face)
                        filepath = self.save_face_image(face_img, self.captured_count + 1)
                        self.captured_count += 1
                        print(f"Manual capture: {filepath}")
        
        except KeyboardInterrupt:
            print("\nCapture interrupted by user")
        
        finally:
            # Cleanup
            cap.release()
            cv2.destroyAllWindows()
            
            # Print summary
            print(f"\nCapture session completed!")
            print(f"Total faces captured: {self.captured_count}")
            print(f"Images saved in: {os.path.abspath(self.output_dir)}")

def main():
    """Main function"""
    try:
        face_capture = FaceCapture()
        face_capture.run_capture()
    except Exception as e:
        print(f"Error: {e}")
        print("Please ensure OpenCV is properly installed and camera is accessible")

if __name__ == "__main__":
    main()