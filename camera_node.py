import cv2
import time
import requests
import os
from yolov5_module import YoloDetector
from face_module import FaceIdentifier

FLASK_API_URL = "http://localhost:5000/api/violation"

def run_camera_node():
    print("Initializing Camera Node...")
    # Initialize ML Modules
    yolo_detector = YoloDetector()
    
    # Needs to be absolute path or relative to this script
    dataset_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dataset')
    face_identifier = FaceIdentifier(dataset_path=dataset_path)

    # Initialize Webcam
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    # To avoid spamming the API with the same violation every frame
    last_violation_time = {}
    COOLDOWN_SECONDS = 10 

    print("Camera Node Running. Press 'q' to quit.")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame.")
            break

        # Run Detectors
        objects = yolo_detector.detect(frame)
        faces = face_identifier.identify(frame)

        # Draw Face Boxes
        for face in faces:
            top, right, bottom, left = face['box']
            name = face['name']
            cv2.rectangle(frame, (left, top), (right, bottom), (255, 0, 0), 2)
            cv2.putText(frame, name, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 0, 0), 2)

        # Draw Object Boxes
        for obj in objects:
            x1, y1, x2, y2 = obj['box']
            cls_name = obj['class']
            conf = obj['confidence']
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
            cv2.putText(frame, f"{cls_name} {conf:.2f}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)

        # Basic Correlation logic: if a phone is detected and a known face is in frame
        # Ideally, we calculate distance between face and phone, but for simplicity, 
        # if both are in frame, we assume standard violation.
        mobile_phones = [obj for obj in objects if obj['class'] == 'mobile_phone']
        
        if mobile_phones:
            known_faces = [f for f in faces if f['name'] != "Unknown"]
            if known_faces:
                for face in known_faces:
                    student_reg = face['name']
                    
                    # Cooldown check
                    current_time = time.time()
                    if student_reg not in last_violation_time or (current_time - last_violation_time[student_reg]) > COOLDOWN_SECONDS:
                        print(f"Violation Detected: {student_reg} is using a mobile phone.")
                        
                        # Save frame to memory and send
                        _, buffer = cv2.imencode('.jpg', frame)
                        files = {'image': ('violation.jpg', buffer.tobytes(), 'image/jpeg')}
                        data = {'reg_no': student_reg, 'type': 'mobile_phone'}
                        
                        try:
                            # Send to Flask asynchronously or blockingly
                            requests.post(FLASK_API_URL, files=files, data=data)
                        except Exception as e:
                            print(f"Failed to send to API: {e}")

                        # Update cooldown
                        last_violation_time[student_reg] = current_time

        cv2.imshow("Classroom Monitor", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    run_camera_node()
