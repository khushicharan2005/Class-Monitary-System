import torch
import cv2

class YoloDetector:
    def __init__(self, model_name='yolov5s'):
        print(f"Loading YOLOv5 model ({model_name})...")
        # Load pre-trained YOLOv5 model from PyTorch Hub
        self.model = torch.hub.load('ultralytics/yolov5', model_name, pretrained=True)
        # 67 is cell phone, 63 is laptop in COCO dataset
        self.target_classes = [67, 63] 

    def detect(self, frame):
        """
        Detects objects in the frame and returns bounding boxes for target classes.
        Returns a list of dicts: [{'class': name, 'confidence': conf, 'box': [x1, y1, x2, y2]}]
        """
        # Convert BGR (OpenCV) to RGB (YOLO)
        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Inference
        results = self.model(img_rgb)
        
        detections = []
        # Results parsing
        # results.xyxy[0] shape: (n, 6) -> [x1, y1, x2, y2, confidence, class]
        for *box, conf, cls in results.xyxy[0].cpu().numpy():
            cls_id = int(cls)
            if cls_id in self.target_classes and conf > 0.4:
                cls_name = 'mobile_phone' if cls_id == 67 else 'laptop'
                detections.append({
                    'class': cls_name,
                    'confidence': float(conf),
                    'box': [int(b) for b in box]
                })
        
        return detections
