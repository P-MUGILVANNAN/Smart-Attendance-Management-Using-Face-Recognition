import cv2
import numpy as np
from typing import Dict, Any, Tuple

class AntiSpoofingEngine:
    def __init__(
        self,
        laplacian_threshold: float = 70.0,
        high_freq_threshold: float = 0.015,
        liveness_score_threshold: float = 0.65
    ):
        self.laplacian_threshold = laplacian_threshold
        self.high_freq_threshold = high_freq_threshold
        self.liveness_score_threshold = liveness_score_threshold

    def analyze_fourier_spectrum(self, gray_face: np.ndarray) -> float:
        """
        Compute high-frequency energy ratio in the 2D Fourier Spectrum.
        Screen replay and printed halftone dots cause strong high-frequency spectral peaks.
        """
        h, w = gray_face.shape
        f = np.fft.fft2(gray_face)
        fshift = np.fft.fftshift(f)
        magnitude_spectrum = np.abs(fshift)

        # Center mask (low frequency region)
        cy, cx = h // 2, w // 2
        radius = min(h, w) // 4
        y, x = np.ogrid[:h, :w]
        dist_from_center = np.sqrt((x - cx)**2 + (y - cy)**2)
        
        low_freq_energy = np.sum(magnitude_spectrum[dist_from_center <= radius])
        high_freq_energy = np.sum(magnitude_spectrum[dist_from_center > radius])
        total_energy = low_freq_energy + high_freq_energy + 1e-8

        return float(high_freq_energy / total_energy)

    def analyze_color_chrominance(self, bgr_face: np.ndarray) -> float:
        """
        Examine YCbCr chroma standard deviation. Real skin exhibits a tight,
        characteristic cluster in Cr and Cb compared to illuminated screens.
        """
        ycbcr = cv2.cvtColor(bgr_face, cv2.COLOR_BGR2YCrCb)
        _, cr, cb = cv2.split(ycbcr)
        cr_std = np.std(cr)
        cb_std = np.std(cb)

        # Screens frequently oversaturate or create unnaturally wide chroma variance
        chroma_dispersion = float(cr_std + cb_std)
        return chroma_dispersion

    def evaluate_liveness(self, bgr_face: np.ndarray) -> Dict[str, Any]:
        """
        Multi-spectral liveness verification combining:
        1. Laplacian surface texture sharpness
        2. 2D FFT High-frequency spectral distribution
        3. Color chrominance characteristics
        """
        if bgr_face is None or bgr_face.size == 0:
            return {
                "is_live": False,
                "liveness_score": 0.0,
                "attack_type": "none",
                "message": "Invalid face region"
            }

        gray = cv2.cvtColor(bgr_face, cv2.COLOR_BGR2GRAY)
        h, w = gray.shape
        if h < 40 or w < 40:
            return {
                "is_live": False,
                "liveness_score": 0.0,
                "attack_type": "none",
                "message": "Face region too small for reliable liveness verification"
            }

        # 1. Texture analysis (Laplacian variance)
        laplacian_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())

        # 2. Fourier frequency ratio
        high_freq_ratio = self.analyze_fourier_spectrum(gray)

        # 3. Chrominance dispersion
        chroma_dispersion = self.analyze_color_chrominance(bgr_face)

        # Attack classification heuristics
        attack_detected = "none"
        score = 1.0

        # Printed photo check: often displays either excessive grain or blur with flat chroma
        if laplacian_var < 35.0:
            score -= 0.45
            attack_detected = "print_photo"
        elif laplacian_var > 1200.0:
            # Overly sharp halftone printing artifacts
            score -= 0.40
            attack_detected = "print_photo"

        # Screen replay check: displays strong high frequency moiré ripples
        if high_freq_ratio > 0.38:
            score -= 0.40
            attack_detected = "screen_replay"

        # Chroma dispersion check
        if chroma_dispersion > 38.0 or chroma_dispersion < 4.0:
            score -= 0.25

        liveness_score = max(0.0, min(1.0, score))
        is_live = liveness_score >= self.liveness_score_threshold

        reason = "Liveness verified (genuine live capture)"
        if not is_live:
            if attack_detected == "print_photo":
                reason = "Potential spoof detected: printed photograph / static 2D reproduction"
            elif attack_detected == "screen_replay":
                reason = "Potential spoof detected: digital screen replay / moiré pattern"
            else:
                reason = "Failed anti-spoofing confidence threshold"

        return {
            "is_live": is_live,
            "liveness_score": round(liveness_score, 4),
            "laplacian_variance": round(laplacian_var, 2),
            "high_freq_ratio": round(high_freq_ratio, 4),
            "chroma_dispersion": round(chroma_dispersion, 2),
            "attack_type": attack_detected,
            "message": reason
        }

anti_spoofing_engine = AntiSpoofingEngine()

