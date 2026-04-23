## What is this project?
Imagine turning your smartphone into a smart camera that can actually understand what it's looking at. This project does exactly that! 

We use an AI "brain" called YOLO (You Only Look Once) to recognize objects in real-time. Then, using basic 10th-grade coordinate geometry (specifically the **Midpoint Formula**!), we build a digital security tripwire that triggers an alarm when an object crosses the center of the screen. It proves that the math you learn in school is actually used to build cool high-tech stuff!

## What are the `.pt` files?
You'll see files here like yolov8s.pt and yolov8n.pt. Think of these as the downloaded "brains" of the AI. They have already studied millions of pictures, so they already know the difference between a person, a dog, and a cell phone right out of the box.

## Why are we using "VirtualBox" and Wi-Fi?
Professional developers often use a "Virtual Machine" (like VirtualBox). This lets us run a completely separate operating system (Ubuntu Linux) safely *inside* a window on a normal Windows laptop. 

Because this virtual computer is highly secure, plugging a physical USB webcam into it can be a huge headache with drivers. So, we outsmarted it! We completely bypassed the USB cables and used an app to stream our phone's camera over the local Wi-Fi network directly into our Python code.

-----
# YOLOv8-Object-Detection-Virtual-Tripwire-VirtualBox-Environment-
This repository contains a foundational Computer Vision project built on Ubuntu. It demonstrates real-time object detection using Ultralytics YOLOv8 and OpenCV.  To bypass VirtualBox's strict USB hardware restrictions and driver issues, this project uses a local Wi-Fi network stream via an Android device as the primary camera feed.

Prerequisites
OS: Ubuntu (Running inside Oracle VirtualBox)

Language: Python 3

Hardware: Android Phone (used as a wireless webcam)

Network: VirtualBox must be set to Bridged Adapter mode so the VM and phone can communicate on the same Local Area Network (LAN).

Setup & Installation
1. Install Required Python Libraries
sudo apt update
sudo apt install python3-pip
pip3 install opencv-python numpy ultralytics

2. Setup the IP Camera

Download IP Webcam from the Google Play Store on your Android device.
Connect your phone to the same Wi-Fi network as your host computer.
Open the app and tap Start server.
Note the IPv4 address displayed at the bottom of the screen (e.g., http://192.168.1.5:8080).

### Project 1: Live Object Detection (detection.py)
This script connects to the local IP camera stream, runs the yolov8s.pt (Small) model for enhanced accuracy, and draws bounding boxes around recognized objects. It includes a frame-skipping algorithm to reduce CPU load inside the virtual machine.

import cv2
from ultralytics import YOLO

# Load the YOLOv8 small model
print("Loading YOLO model...")
model = YOLO('yolov8s.pt') 

# Connect to the Android IP Webcam (Update IP as needed)
cap = cv2.VideoCapture('http://192.168.1.5:8080/video')
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

print("Starting video stream. Press 'q' to quit.")

frame_count = 0 
annotated_frame = None 

while True:
    ret, frame = cap.read()
    if not ret:
        print("Lost connection to the camera.")
        break
        
  frame_count += 1

  # Process every 3rd frame to reduce VM CPU load
  if frame_count % 3 == 0:
        frame = cv2.resize(frame, (640, 480))
        results = model(frame, conf=0.6)
        annotated_frame = results[0].plot()

  if annotated_frame is not None:
        cv2.imshow('Live Object Detection', annotated_frame)

  if cv2.waitKey(1) == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
<img width="1600" height="840" alt="image" src="https://github.com/user-attachments/assets/fddec100-ea3b-406a-8099-a58891589bf2" />
<img width="1600" height="842" alt="image" src="https://github.com/user-attachments/assets/937b4557-754e-472e-94fd-5438e2570be3" />

### Project 2: The Virtual Tripwire (tripwire.py)
This script takes the raw bounding box data from YOLO and applies spatial logic. It draws a central "tripwire" on the screen. If the calculated center-point of a detected object crosses the line, the system triggers an alert and changes the UI state.

import cv2
from ultralytics import YOLO

print("Loading YOLO model...")
model = YOLO('yolov8s.pt') 

cap = cv2.VideoCapture('http://192.168.1.5:8080/video')
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

print("Starting Virtual Tripwire. Press 'q' to quit.")

frame_count = 0 
annotated_frame = None 
TRIPWIRE_X = 320 # Center of a 640px wide frame

while True:
    ret, frame = cap.read()
    if not ret:
        print("Lost connection to the camera.")
        break
        
  frame_count += 1

  if frame_count % 3 == 0:
        frame = cv2.resize(frame, (640, 480))
        results = model(frame, conf=0.6)
        annotated_frame = frame.copy()
        
  # Draw the virtual tripwire
  cv2.line(annotated_frame, (TRIPWIRE_X, 0), (TRIPWIRE_X, 480), (255, 0, 0), 2)
        
  # Extract coordinates and apply spatial logic
  for box in results[0].boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0]) 
            center_x = int((x1 + x2) / 2)
            center_y = int((y1 + y2) / 2)
            
  if center_x < TRIPWIRE_X:
                color = (0, 255, 0) # SAFE (Green)
                status = "SAFE"
            else:
                color = (0, 0, 255) # BREACH (Red)
                status = "BREACH!"
                print(f"🚨 ALERT: Object crossed the tripwire! (X={center_x})")
            
 # Draw custom UI
  cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
            cv2.circle(annotated_frame, (center_x, center_y), 5, color, -1)
            cv2.putText(annotated_frame, status, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

  if annotated_frame is not None:
        cv2.imshow('Live Tripwire', annotated_frame)

  if cv2.waitKey(1) == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

<img width="1600" height="797" alt="WhatsApp Image 2026-04-23 at 11 35 33" src="https://github.com/user-attachments/assets/ac9d4002-3e22-46af-8557-5ac741d05464" />
<img width="1600" height="694" alt="image" src="https://github.com/user-attachments/assets/92266af0-b7f0-4436-b73a-3dac54e7b9d1" />


### Troubleshooting Log
1. VirtualBox Clipboard Not Working: Bypassed Windows 11 / VirtualBox shared clipboard bugs by using cloud documents (Google Docs/Email) and copying directly within the Ubuntu guest OS browser (Firefox).

2. Connection Refused / Timed Out: VirtualBox defaults to "NAT" networking, which blocks local IP access. Fixed by changing VM Network Settings to Bridged Adapter. Always ensure the Android IP matches the script, as routers reassign IPs dynamically.
<img width="1600" height="791" alt="image" src="https://github.com/user-attachments/assets/adc29203-d8e1-4d6f-a6a4-147ef946cc3e" />

3. Extreme Latency: Deep learning models bottleneck on VM CPUs. Mitigated by lowering camera stream resolution, forcing OpenCV buffer size to 1 (cv2.CAP_PROP_BUFFERSIZE, 1), and implementing a modulus frame-skipping loop.

NOTE: IF YOUR USING MY CODE, PLEASE MAKE SURE THAT THE INDENDATION IS CORRECT. I ADJUSTED THE INDENDATION AS THE CODES DIDNT SHOW UP PROPERLY WHILE TRANSFERRING HERE. THANK YOU!

### MAKE SURE YOUR FILES LOOK LIKE THIS WHILE CREATING:
<img width="730" height="439" alt="image" src="https://github.com/user-attachments/assets/7149a570-4a1b-4407-a3c6-8e49474c9b45" />
<img width="207" height="101" alt="image" src="https://github.com/user-attachments/assets/50ad00b7-82de-4d22-adb5-2f4219045cbe" />
In the 2nd image i have created the tripwire program induvidually, you can even push it inside the folder of obj_det and run it.

### Use the below code to push the tripwire files also into the obj_det folder (in a fun way instead of dragging and dropping)
mv tripwire.py yolov8s.pt object_det/
<img width="1841" height="817" alt="image" src="https://github.com/user-attachments/assets/d2ee75b1-73e0-4160-ab50-cc5feeef4bb9" />

I WILL TRY TO UPLOAD MORE PROJECTS HERE, MOSTLY BASIC ONES SO THAT IT WILL BE EASY WHEN YOU USE YOLOv8 AND CAMERAS IN YOUR PROJECT


