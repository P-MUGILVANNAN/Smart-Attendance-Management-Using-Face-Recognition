import math
import numpy as np
from typing import List, Dict, Any, Optional, Tuple

class FaceMatcher:
    def __init__(self, threshold: float = 0.62):
        self.threshold = threshold

    @staticmethod
    def cosine_similarity(embedding_a: List[float], embedding_b: List[float]) -> float:
        """Calculate cosine similarity between two L2-normalized feature vectors."""
        vec_a = np.array(embedding_a, dtype=np.float32)
        vec_b = np.array(embedding_b, dtype=np.float32)

        norm_a = np.linalg.norm(vec_a)
        norm_b = np.linalg.norm(vec_b)

        if norm_a == 0 or norm_b == 0:
            return 0.0

        dot_product = np.dot(vec_a, vec_b)
        similarity = float(dot_product / (norm_a * norm_b))
        # Clip to [-1.0, 1.0] for numerical stability
        return float(np.clip(similarity, -1.0, 1.0))

    @staticmethod
    def similarity_to_confidence(similarity: float, threshold: float = 0.62, steepness: float = 14.0) -> float:
        """
        Calibrated Sigmoid Mapping converting raw cosine similarity into an intuitive
        identity posterior confidence score [0.0 - 100.0%].
        """
        # Centers sigmoid at threshold so threshold gives 50%, high similarity approaches 99.9%
        val = 1.0 / (1.0 + math.exp(-steepness * (similarity - threshold)))
        return round(val * 100.0, 2)

    def find_best_match(
        self,
        query_embedding: List[float],
        enrolled_templates: List[Dict[str, Any]], # List of {student_id, student_name, registration_id, embedding}
        custom_threshold: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Compare query embedding against registered student templates.
        Returns the top matching student, similarity, and match decision.
        """
        eff_threshold = custom_threshold if custom_threshold is not None else self.threshold

        if not enrolled_templates:
            return {
                "matched": False,
                "student_id": None,
                "full_name": "Unknown",
                "registration_id": "UNKNOWN",
                "similarity": 0.0,
                "confidence_percentage": 0.0,
                "status": "no_enrolled_faces"
            }

        best_score = -1.0
        best_match = None

        for record in enrolled_templates:
            score = self.cosine_similarity(query_embedding, record["embedding"])
            if score > best_score:
                best_score = score
                best_match = record

        confidence = self.similarity_to_confidence(best_score, eff_threshold)

        if best_match is not None and best_score >= eff_threshold:
            return {
                "matched": True,
                "student_id": best_match["student_id"],
                "full_name": best_match["full_name"],
                "registration_id": best_match["registration_id"],
                "similarity": round(best_score, 4),
                "confidence_percentage": confidence,
                "status": "verified"
            }

        return {
            "matched": False,
            "student_id": None,
            "full_name": "Unknown Person",
            "registration_id": "UNKNOWN",
            "similarity": round(max(0.0, best_score), 4),
            "confidence_percentage": confidence if best_score > 0 else 0.0,
            "status": "unrecognized"
        }

face_matcher = FaceMatcher()

