import cv2
import numpy as np
from pathlib import Path
from ultralytics import YOLO
from config import config

MODEL_PATH = Path(__file__).parent / "yolov8n.pt"


class PersonDetector:
    def __init__(self, model_path: str = "yolov8n.pt"):
        print(f"[Detector] Loading YOLOv8 nano model ({model_path})...")
        self.model = YOLO(model_path)
        print("[Detector] Model ready.")

    def detect(self, frame: np.ndarray) -> dict:
        """
        Runs person detection on a BGR image frame.
        Returns:
            dict with 'detected', 'count', 'max_conf', 'boxes', 'annotated_frame'
        """
        if frame is None or frame.size == 0:
            return {
                "detected": False,
                "count": 0,
                "max_conf": 0.0,
                "boxes": [],
                "annotated_frame": frame
            }

        conf_thresh = config.get("confidence_threshold", 0.40)
        
        # Run inference on resized representation if frame is huge, or native 640
        # ultralytics handles resizing internally with imgsz=640
        results = self.model.predict(
            source=frame,
            classes=[0],       # 0 = person in COCO dataset
            conf=conf_thresh,
            imgsz=640,
            verbose=False
        )

        detected_boxes = []
        max_conf = 0.0
        annotated = frame.copy()

        if results and len(results) > 0:
            boxes = results[0].boxes
            for box in boxes:
                cls_id = int(box.cls[0].item())
                confidence = float(box.conf[0].item())
                if cls_id == 0 and confidence >= conf_thresh:
                    xyxy = box.xyxy[0].cpu().numpy().astype(int)
                    detected_boxes.append(xyxy)
                    if confidence > max_conf:
                        max_conf = confidence

                    # Draw stylish bounding box
                    x1, y1, x2, y2 = xyxy
                    # Green bounding box with rounded corner accents
                    cv2.rectangle(annotated, (x1, y1), (x2, y2), (46, 204, 113), 2)
                    
                    label = f"Teacher {int(confidence * 100)}%"
                    (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
                    cv2.rectangle(annotated, (x1, y1 - th - 8), (x1 + tw + 8, y1), (46, 204, 113), -1)
                    cv2.putText(annotated, label, (x1 + 4, y1 - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        is_detected = len(detected_boxes) > 0

        # If no teacher, draw subtle indicator on annotated frame
        if not is_detected:
            h, w = annotated.shape[:2]
            status_text = "STATUS: NO PERSON DETECTED"
            (tw, th), _ = cv2.getTextSize(status_text, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
            # Overlay banner at bottom
            overlay = annotated.copy()
            cv2.rectangle(overlay, (0, h - 40), (w, h), (30, 30, 30), -1)
            cv2.addWeighted(overlay, 0.7, annotated, 0.3, 0, annotated)
            cv2.putText(annotated, status_text, (20, h - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 165, 255), 2)

        return {
            "detected": is_detected,
            "count": len(detected_boxes),
            "max_conf": max_conf,
            "boxes": detected_boxes,
            "annotated_frame": annotated
        }


# Lazy loaded singleton
_detector_instance = None


def get_detector() -> PersonDetector:
    global _detector_instance
    if _detector_instance is None:
        _detector_instance = PersonDetector()
    return _detector_instance
