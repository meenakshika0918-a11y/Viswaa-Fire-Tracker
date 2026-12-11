
from ultralytics import YOLO


class FireModel:

    def __init__(self, model_path, confidence=0.40):
        self.model = YOLO(model_path)
        self.confidence = confidence

    def detect(self, image):
        results = self.model.predict(
            source=image,
            conf=self.confidence,
            verbose=False
        )

        detections = []

        for result in results:
            if result.boxes is None:
                continue

            for box in result.boxes:
                coordinates = box.xyxy[0].cpu().numpy()
                confidence = float(box.conf[0].cpu().item())
                class_id = int(box.cls[0].cpu().item())

                label = self.model.names.get(class_id, str(class_id))

                detections.append({
                    "bbox": coordinates.astype(int),
                    "confidence": confidence,
                    "class_id": class_id,
                    "label": str(label)
                })

        return detections

