import cv2
import numpy as np
import serial
import time
import pyttsx3
from os import listdir
from os.path import isfile, join, exists
import logging
from datetime import datetime
import json

class FaceLockSystem:
    def __init__(self):
        # ---------------- Configuration ----------------
        self.DATA_PATH = r"C:\Users\udaym\Downloads\FACELOCKING-DOOR-USING-PYTHON-AND-ARDUINO-PROGRAMING-master\FACELOCKING-DOOR-USING-PYTHON-AND-ARDUINO-PROGRAMING-master\captured_faces_20251028_204945"
        self.COM_PORT = 'COM6'
        self.BAUD_RATE = 9600
        self.FACE_CONFIDENCE_THRESHOLD = 75   # minimum confidence %
        self.CONSECUTIVE_THRESHOLD = 10        # how many frames to confirm
        self.UNLOCK_DURATION = 5              # seconds
        self.MAX_ATTEMPTS = 50  

        # State variables
        self.consecutive_success = 0
        self.fail_count = 0
        self.notfound_count = 0
        self.door_opened = False
        self.attempts_log = []

        # Initialize components
        self.setup_logging()
        self.setup_tts()
        self.setup_serial()
        self.load_training_data()
        self.setup_face_detector()

    # ---------------- Setup functions ----------------
    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[logging.FileHandler('face_lock.log'), logging.StreamHandler()]
        )
        self.logger = logging.getLogger(__name__)

    def setup_tts(self):
        try:
            self.engine = pyttsx3.init('sapi5')
            voices = self.engine.getProperty('voices')
            self.engine.setProperty("voice", voices[0].id)
            self.engine.setProperty("rate", 140)
        except Exception as e:
            self.logger.error(f"TTS init failed: {e}")
            self.engine = None

    def speak(self, text):
        self.logger.info(f"TTS: {text}")
        if self.engine:
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except:
                pass

    def setup_serial(self):
        self.ard = None
        try:
            self.ard = serial.Serial(self.COM_PORT, self.BAUD_RATE, timeout=1)
            time.sleep(2)
            self.logger.info("Serial connected to Arduino")
            self.speak("System connected to door controller")
        except serial.SerialException as e:
            self.logger.error(f"Serial failed: {e}")
            self.speak("Warning: Cannot connect to door controller")

    def load_training_data(self):
        self.logger.info("Loading training data...")
        if not exists(self.DATA_PATH):
            raise FileNotFoundError(f"Data path not found: {self.DATA_PATH}")
        
        files = [f for f in listdir(self.DATA_PATH) if isfile(join(self.DATA_PATH, f))]
        if not files:
            raise ValueError("No training images found")

        training_data, labels = [], []
        for i, file in enumerate(files):
            img = cv2.imread(join(self.DATA_PATH, file), cv2.IMREAD_GRAYSCALE)
            if img is not None:
                img = cv2.resize(img, (200, 200))
                training_data.append(np.array(img, dtype=np.uint8))
                labels.append(i)
        labels = np.array(labels, dtype=np.int32)

        try:
            self.model = cv2.face.LBPHFaceRecognizer_create()
        except AttributeError:
            raise Exception("Install opencv-contrib-python for LBPHFaceRecognizer")

        self.model.train(np.array(training_data), labels)
        self.logger.info(f"Training complete: {len(training_data)} images loaded")

    def setup_face_detector(self):
        cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        if not exists(cascade_path):
            raise FileNotFoundError(f"Haar cascade not found: {cascade_path}")
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        if self.face_cascade.empty():
            raise ValueError("Failed to load face cascade")

    # ---------------- Face detection ----------------
    def preprocess_face(self, gray_face):
        gray_face = cv2.equalizeHist(gray_face)
        gray_face = cv2.GaussianBlur(gray_face, (3, 3), 0)
        return gray_face

    def detect_face(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5, minSize=(100,100)
        )
        if len(faces) == 0:
            return frame, None
        x, y, w, h = max(faces, key=lambda rect: rect[2]*rect[3])
        cv2.rectangle(frame, (x,y), (x+w, y+h), (0,255,255), 2)
        roi = gray[y:y+h, x:x+w]
        roi = cv2.resize(roi, (200,200))
        roi = self.preprocess_face(roi)
        return frame, roi

    # ---------------- Door control ----------------
    def unlock_door(self):
        if self.door_opened: 
            return
        self.door_opened = True
        self.logger.info("Door unlocked")
        self.speak("Face recognized. Door opening for 5 seconds.")
        if self.ard and self.ard.is_open:
            try:
                self.ard.write(b'a')
            except serial.SerialException:
                self.logger.error("Failed to send unlock command")
        start_time = time.time()
        while time.time() - start_time < self.UNLOCK_DURATION:
            ret, frame = self.cap.read()
            if ret:
                cv2.putText(frame, "DOOR UNLOCKED", (200,300), cv2.FONT_HERSHEY_SIMPLEX, 2, (0,255,0), 3)
                cv2.imshow("Face Lock System", frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
        self.speak("Door closing")
        self.consecutive_success = 0
        self.door_opened = False

    # ---------------- Main loop ----------------
    def run(self):
        self.logger.info("Face Lock System Started")
        self.speak("Face recognition system activated")
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

        if not self.cap.isOpened():
            self.logger.error("Cannot open camera")
            self.speak("Camera error. System cannot start.")
            return

        try:
            while True:
                ret, frame = self.cap.read()
                if not ret:
                    continue

                img, face = self.detect_face(frame)
                confidence = None
                status = "Scanning..."
                color = (255,255,255)

                if face is not None:
                    label, confidence_value = self.model.predict(face)
                    confidence = max(0, min(100, int((1 - confidence_value / 300) * 100)))
                    if confidence >= self.FACE_CONFIDENCE_THRESHOLD:
                        self.consecutive_success += 1
                        self.fail_count = 0
                        status = f"Recognized ({self.consecutive_success})"
                        color = (0,255,0)
                    else:
                        self.consecutive_success = 0
                        self.fail_count += 1
                        status = "Not Recognized"
                        color = (0,0,255)
                else:
                    self.consecutive_success = 0
                    self.notfound_count += 1
                    status = "Face Not Found"
                    color = (0,0,255)

                # Unlock condition (face must be detected and consecutive success reached)
                if (face is not None and 
                    confidence is not None and
                    confidence >= self.FACE_CONFIDENCE_THRESHOLD and
                    self.consecutive_success >= self.CONSECUTIVE_THRESHOLD and
                    not self.door_opened):
                    self.unlock_door()

                # Display status
                cv2.putText(img, status, (50,50), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
                if confidence is not None:
                    cv2.putText(img, f"Confidence: {confidence}%", (50,100), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                cv2.imshow("Face Lock System", img)

                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break

                if self.fail_count >= self.MAX_ATTEMPTS or self.notfound_count >= self.MAX_ATTEMPTS:
                    self.speak("Maximum attempts reached. System locking.")
                    break

        except KeyboardInterrupt:
            self.logger.info("Interrupted by user")
        finally:
            self.cap.release()
            cv2.destroyAllWindows()
            if self.ard and self.ard.is_open:
                self.ard.close()
            self.logger.info("System shutdown")
            self.speak("System shutdown complete")

# ---------------- Entry point ----------------
def main():
    try:
        system = FaceLockSystem()
        system.run()
    except Exception as e:
        logging.error(f"System failed: {e}")
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
