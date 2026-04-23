import cv2
from ultralytics import YOLO

print("Loading YOLO model...")
model = YOLO('yolov8s.pt') 

# Connect to the IP Webcam
cap = cv2.VideoCapture('http://192.168.1.4:8080/video')
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

print("Starting Virtual Tripwire. Press 'q' to quit.")

frame_count = 0 
annotated_frame = None 

# Define our tripwire X-coordinate (middle of a 640-pixel wide frame)
TRIPWIRE_X = 320

while True:
    ret, frame = cap.read()
    if not ret:
        print("Lost connection to the camera.")
        break
        
    frame_count += 1

    # Keep the frame skip for speed
    if frame_count % 3 == 0:
        # Resize to standard dimensions so our math is predictable
        frame = cv2.resize(frame, (640, 480))
        
        # Run YOLO detection
        results = model(frame, conf=0.6)
        
        # Start with the raw frame so we can draw our own graphics on it
        annotated_frame = frame.copy()
        
        # 1. Draw the virtual tripwire (A vertical blue line down the middle)
        # cv2.line(image, start_point, end_point, color(B,G,R), thickness)
        cv2.line(annotated_frame, (TRIPWIRE_X, 0), (TRIPWIRE_X, 480), (255, 0, 0), 2)
        
        # 2. Loop through every object YOLO found in this specific frame
        for box in results[0].boxes:
            # Extract box coordinates (x1,y1 is top-left. x2,y2 is bottom-right)
            x1, y1, x2, y2 = map(int, box.xyxy[0]) 
            
            # Calculate the center coordinates of the object
            center_x = int((x1 + x2) / 2)
            center_y = int((y1 + y2) / 2)
            
            # 3. THE SPATIAL LOGIC (Tripwire Trigger)
            if center_x < TRIPWIRE_X:
                # Object is on the left side
                color = (0, 255, 0) # Green in BGR
                status = "SAFE"
            else:
                # Object crossed to the right side
                color = (0, 0, 255) # Red in BGR
                status = "BREACH!"
                print(f"🚨 ALERT: Object crossed the tripwire! (X={center_x})")
            
            # Draw the bounding box using our custom color
            cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
            
            # Draw a dot in the exact center
            cv2.circle(annotated_frame, (center_x, center_y), 5, color, -1)
            
            # Write the status text above the box
            cv2.putText(annotated_frame, status, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

    # Display the final frame
    if annotated_frame is not None:
        cv2.imshow('Live Tripwire', annotated_frame)

    if cv2.waitKey(1) == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
