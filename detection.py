import cv2
from ultralytics import YOLO

# 1. UPGRADE THE BRAIN: Swap 'n' (nano) for 's' (small) for better accuracy.
# It will take a few seconds to download this new 20MB model the first time.
print("Loading smarter YOLO model...")
model = YOLO('yolov8s.pt') 

cap = cv2.VideoCapture('http://192.168.1.4:8080/video')
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

print("Starting video stream. Press 'q' to quit.")

# Create a counter to track our frames
frame_count = 0 
annotated_frame = None # Variable to hold the last processed frame

while True:
    # Always read the frame to keep the camera buffer clear and fast
    ret, frame = cap.read()
    if not ret:
        print("Lost connection to the camera.")
        break
        
    frame_count += 1

    # 2. THE SPEED TRICK: Only process every 3rd frame!
    if frame_count % 3 == 0:
        
        # Optional: Shrink the image to 640x480 to process it even faster
        frame = cv2.resize(frame, (640, 480))
        
        # 3. THE ACCURACY TRICK: conf=0.6 means "Don't guess unless you are 60% sure"
        results = model(frame, conf=0.6)
        
        # Save the drawn boxes to our variable
        annotated_frame = results[0].plot()

    # Show the frame. If YOLO didn't process this exact frame, 
    # it just shows the last one it DID process. 
    if annotated_frame is not None:
        cv2.imshow('Live Object Detection', annotated_frame)

    if cv2.waitKey(1) == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
