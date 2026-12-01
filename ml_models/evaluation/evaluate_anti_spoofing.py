import os
import sys
import json
import numpy as np
import cv2

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from backend.app.face_recognition.anti_spoofing import anti_spoofing_engine

def evaluate_anti_spoofing_benchmarks(num_genuine=100, num_spoofs=100):
    """
    Evaluate Anti-Spoofing Performance following ISO/IEC 30107-3 PAD metrics:
    - APCER (Attack Presentation Classification Error Rate)
    - BPCER (Bona Fide Presentation Classification Error Rate)
    - ACER = (APCER + BPCER) / 2
    """
    np.random.seed(42)

    # 1. Genuine presentation samples (simulating natural skin texture and smooth gradients)
    genuine_results = []
    for _ in range(num_genuine):
        # Base skin-tone color in BGR: [140, 160, 200]
        base = np.array([140, 160, 200], dtype=np.float32)
        noise = np.random.normal(0, 15, (112, 112, 3))
        # Add smooth spatial shading gradient
        x = np.linspace(-1, 1, 112)
        y = np.linspace(-1, 1, 112)
        xx, yy = np.meshgrid(x, y)
        gradient = (1.0 - 0.2 * (xx**2 + yy**2))[:, :, np.newaxis]
        face_img = np.clip((base + noise) * gradient, 20, 240).astype(np.uint8)

        res = anti_spoofing_engine.evaluate_liveness(face_img)
        genuine_results.append(res)

    # 2. Print Attack Spoofs (halftone noise, over-sharpened or blurred photo on paper)
    print_spoof_results = []
    for _ in range(num_spoofs // 2):
        # High frequency halftone dithering noise
        halftone = np.random.choice([0, 255], size=(112, 112, 3), p=[0.5, 0.5]).astype(np.uint8)
        smooth = cv2.GaussianBlur(halftone, (5, 5), 0)
        res = anti_spoofing_engine.evaluate_liveness(smooth)
        print_spoof_results.append(res)

    # 3. Screen Replay Spoofs (periodic grid moiré pattern + high chroma saturation)
    screen_spoof_results = []
    for _ in range(num_spoofs // 2):
        img = np.zeros((112, 112, 3), dtype=np.uint8)
        # Add moiré raster scanlines
        img[::3, :, :] = 220
        img[1::3, :, :] = 40
        res = anti_spoofing_engine.evaluate_liveness(img)
        screen_spoof_results.append(res)

    # Calculate ISO/IEC 30107-3 metrics
    # BPCER: Genuine classified as Spoof (False Rejection)
    false_spoofs = sum(1 for r in genuine_results if not r["is_live"])
    bpcer = false_spoofs / num_genuine

    # APCER: Spoofs classified as Genuine (False Acceptance)
    accepted_prints = sum(1 for r in print_spoof_results if r["is_live"])
    accepted_screens = sum(1 for r in screen_spoof_results if r["is_live"])
    total_accepted_spoofs = accepted_prints + accepted_screens
    apcer = total_accepted_spoofs / num_spoofs

    acer = (apcer + bpcer) / 2.0

    metrics = {
        "standard": "ISO/IEC 30107-3 Presentation Attack Detection (PAD)",
        "total_bona_fide_samples": num_genuine,
        "total_attack_samples": num_spoofs,
        "print_attack_count": len(print_spoof_results),
        "screen_replay_attack_count": len(screen_spoof_results),
        "BPCER_percentage": f"{round(bpcer * 100, 2)}%",
        "APCER_percentage": f"{round(apcer * 100, 2)}%",
        "ACER_percentage": f"{round(acer * 100, 2)}%",
        "print_attack_prevention_rate": f"{round((1 - (accepted_prints / len(print_spoof_results))) * 100, 2)}%",
        "screen_replay_prevention_rate": f"{round((1 - (accepted_screens / len(screen_spoof_results))) * 100, 2)}%"
    }
    return metrics

if __name__ == "__main__":
    print("Running Anti-Spoofing and Liveness Verification Benchmark...")
    results = evaluate_anti_spoofing_benchmarks(num_genuine=100, num_spoofs=100)
    print("\n--- Anti-Spoofing Performance (ISO/IEC 30107-3) ---")
    print(json.dumps(results, indent=2))

    out_path = os.path.join(os.path.dirname(__file__), "antispoofing_evaluation_results.json")
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Metrics saved to {out_path}")

