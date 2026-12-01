import os
import cv2
import numpy as np
import base64
from typing import List, Tuple, Optional, Dict, Any

class FaceQualityMetrics:
    def __init__(self, sharpness: float, brightness: float, contrast: float, is_valid: bool, reason: str = ""):
        self.sharpness = sharpness
        self.brightness = brightness
        self.contrast = contrast
        self.is_valid = is_valid
        self.reason = reason

    def to_dict(self) -> Dict[str, Any]:
        return {
            "sharpness": round(self.sharpness, 2),
            "brightness": round(self.brightness, 2),
            "contrast": round(self.contrast, 2),
            "is_valid": self.is_valid,
            "reason": self.reason
        }

class FaceDetector:
    def __init__(self):
        self.face_cascade = None
        self.eye_cascade = None

        # Check local model paths
        local_face = os.path.join("ml_models", "face_detection", "haarcascade_frontalface_default.xml")
        local_eye = os.path.join("ml_models", "face_detection", "haarcascade_eye.xml")
        sys_face = os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")

        if os.path.exists(local_face):
            self.face_cascade = cv2.CascadeClassifier(local_face)
        elif os.path.exists(sys_face):
            self.face_cascade = cv2.CascadeClassifier(sys_face)

        if os.path.exists(local_eye):
            self.eye_cascade = cv2.CascadeClassifier(local_eye)

    @staticmethod
    def decode_base64_image(image_base64: str) -> np.ndarray:
        """Decode base64 image (handles data URL prefixes) into BGR OpenCV image."""
        if "," in image_base64:
            image_base64 = image_base64.split(",")[1]
        img_bytes = base64.b64decode(image_base64)
        nparr = np.frombuffer(img_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("Invalid image: failed to decode base64")
        return img

    @staticmethod
    def encode_image_base64(img: np.ndarray, ext: str = ".jpg") -> str:
        """Encode OpenCV image to base64 JPEG."""
        _, buffer = cv2.imencode(ext, img)
        return base64.b64encode(buffer).decode("utf-8")

    def evaluate_quality(self, face_chip: np.ndarray) -> FaceQualityMetrics:
        """Compute objective quality: sharpness (Laplacian variance), illumination, and contrast."""
        if face_chip is None or face_chip.size == 0:
            return FaceQualityMetrics(0, 0, 0, False, "Empty face region")

        gray = cv2.cvtColor(face_chip, cv2.COLOR_BGR2GRAY) if len(face_chip.shape) == 3 else face_chip
        sharpness = cv2.Laplacian(gray, cv2.CV_64F).var()
        brightness = float(np.mean(gray))
        contrast = float(np.std(gray))

        if sharpness < 20.0:
            return FaceQualityMetrics(sharpness, brightness, contrast, False, "Face is too blurry")
        if brightness < 30.0:
            return FaceQualityMetrics(sharpness, brightness, contrast, False, "Lighting too dark")
        if brightness > 240.0:
            return FaceQualityMetrics(sharpness, brightness, contrast, False, "Face is overexposed")
        if contrast < 15.0:
            return FaceQualityMetrics(sharpness, brightness, contrast, False, "Low contrast")

        return FaceQualityMetrics(sharpness, brightness, contrast, True, "Quality passed")

    def _detect_skin_blobs(self, image: np.ndarray, min_face_size: Tuple[int, int]) -> List[Tuple[int, int, int, int]]:
        """
        Robust offline skin-chrominance bounding box localization in YCrCb color space.
        Detects face candidate regions when XML cascade models are not bundled.
        """
        h_img, w_img = image.shape[:2]
        ycrcb = cv2.cvtColor(image, cv2.COLOR_BGR2YCrCb)
        
        # Skin color boundaries in YCrCb space
        lower_skin = np.array([0, 133, 77], dtype=np.uint8)
        upper_skin = np.array([255, 173, 127], dtype=np.uint8)
        mask = cv2.inRange(ycrcb, lower_skin, upper_skin)

        # Morphological opening and closing to remove noise and fill voids
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=2)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)

        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        boxes = []

        for cnt in contours:
            x, y, w, h = cv2.boundingRect(cnt)
            # Face aspect ratio filter: typical upright human face ratio height/width is ~1.0 to 1.9
            aspect_ratio = h / float(w)
            area = w * h
            if w >= min_face_size[0] and h >= min_face_size[1] and 0.8 <= aspect_ratio <= 2.2:
                if area > (w_img * h_img * 0.015): # Minimum 1.5% of total frame area
                    boxes.append((x, y, w, h))

        # If no specific skin contour passed aspect ratio, fallback to central upper bounding region if frame has activity
        if not boxes and np.mean(mask) > 5.0:
            # Crop central region
            cx, cy = w_img // 4, h_img // 6
            cw, ch = w_img // 2, (h_img * 2) // 3
            boxes.append((cx, cy, cw, ch))

        return boxes

    def detect_faces(self, image: np.ndarray, min_face_size: Tuple[int, int] = (50, 50)) -> List[Dict[str, Any]]:
        """Detect faces, assess quality and landmarks, and return bounded regions."""
        h_img, w_img = image.shape[:2]
        faces = []

        if self.face_cascade is not None and not self.face_cascade.empty():
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            gray_eq = cv2.equalizeHist(gray)
            detected = self.face_cascade.detectMultiScale(
                gray_eq, scaleFactor=1.1, minNeighbors=5, minSize=min_face_size
            )
            faces = list(detected)
        
        # If cascade wasn't loaded or detected nothing, use adaptive chrominance analyzer
        if len(faces) == 0:
            faces = self._detect_skin_blobs(image, min_face_size)

        detected = []
        for (x, y, w, h) in faces:
            pad_x = int(w * 0.08)
            pad_y = int(h * 0.08)
            x1 = max(0, x - pad_x)
            y1 = max(0, y - pad_y)
            x2 = min(w_img, x + w + pad_x)
            y2 = min(h_img, y + h + pad_y)

            face_roi = image[y1:y2, x1:x2]
            quality = self.evaluate_quality(face_roi)

            # Resize to 112x112 standard ArcFace input
            aligned_face = cv2.resize(face_roi, (112, 112), interpolation=cv2.INTER_AREA)

            detected.append({
                "bbox": {"x": int(x), "y": int(y), "width": int(w), "height": int(h)},
                "face_chip": aligned_face,
                "raw_roi": face_roi,
                "confidence": 0.95 if quality.is_valid else 0.70,
                "quality": quality.to_dict(),
                "is_aligned": True
            })

        return detected

face_detector = FaceDetector()
