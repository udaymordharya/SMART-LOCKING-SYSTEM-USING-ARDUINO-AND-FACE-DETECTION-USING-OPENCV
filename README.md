<<<<<<< HEAD
<h1>🔐 SMART LOCKING SYSTEM USING ARDUINO AND FACE DETECTION USING OPENCV</h1>

->> This project demonstrates an intelligent **door locking system** that uses **facial recognition** for secure and contactless access.  
->> The user’s face is detected using the **laptop camera**, verified in real time, and if recognized, the **Arduino unlocks the solenoid lock** for a short duration.  
->> The system provides a **safe, cost-effective, and user-friendly** way to control physical access.  
->> The project integrates **Python (for face detection)** and **C/C++ (for Arduino control)**.  
->> The **Arduino Uno** serves as the control unit for the locking mechanism.  

---

<h1>🧠 PROJECT OVERVIEW</h1>

->> The **Python program** performs facial recognition using OpenCV and sends commands to the **Arduino** via serial communication.  
->> When a recognized face is detected, the Python code sends a signal ('U' for unlock) through USB.  
->> The Arduino receives the signal and triggers a **relay module or MOSFET driver** to activate the **12V solenoid lock**.  
->> After a few seconds, the solenoid is de-energized, and the door locks automatically again.

---

<h1>⚙️ REQUIRED COMPONENTS</h1>

1. Arduino UNO 
2. Solenoid Lock (12V DC)  
3. 12V DC Power Supply  
4. 1-Channel Relay Module
5. Jumper Wires and Breadboard  
6. USB Cable (Laptop ↔ Arduino)  

![Arduino Setup](/photo/arduino_lock.jpg)

---

<h1>📚 REQUIRED PYTHON LIBRARIES</h1>

1. **OpenCV** – for face detection and recognition  
2. **PySerial** – for serial communication between Python and Arduino  
3. **NumPy** – for image data processing  
4. **Pyttsx3** – for voice feedback (optional)

You can install them using:
```bash
pip install opencv-python pyserial numpy pyttsx3
=======
# SMART-LOCKING-SYSTEM-USING-ARDUINO-AND-FACE-DETECTION-USING-OPENCV
>>>>>>> 7339d0cf15e136ad04e60a7227c8f69668b21232
