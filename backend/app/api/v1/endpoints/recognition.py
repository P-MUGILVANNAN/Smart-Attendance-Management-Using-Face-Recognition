import time
from datetime import datetime
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.core.database import get_db
from backend.app.core.security import decrypt_embedding
from backend.app.models.models import (
    FaceTemplate, FaceProfile, Student, RecognitionLog, LivenessLog, AttendanceSession
)
from backend.app.schemas.schemas import (
    FaceRecognitionFrameRequest, RecognitionFrameResponse, RecognitionMatch,
    BoundingBox, LivenessCheckRequest, LivenessCheckResponse
)
from backend.app.face_recognition.face_detector import face_detector
from backend.app.face_recognition.face_embedder import face_embedder
from backend.app.face_recognition.face_matcher import face_matcher
from backend.app.face_recognition.anti_spoofing import anti_spoofing_engine
from backend.app.attendance.attendance_engine import attendance_engine

router = APIRouter()

def _load_active_student_templates(db: Session) -> List[Dict[str, Any]]:
    """Retrieve all active student face templates and decrypt embeddings in memory."""
    templates = (
        db.query(FaceTemplate, Student)
        .join(FaceProfile, FaceTemplate.face_profile_id == FaceProfile.id)
        .join(Student, FaceTemplate.student_id == Student.id)
        .filter(FaceProfile.is_active == True, Student.status == "active")
        .all()
    )

    loaded = []
    for tmpl, st in templates:
        try:
            emb = decrypt_embedding(tmpl.embedding_encrypted)
            loaded.append({
                "student_id": st.id,
                "full_name": st.full_name,
                "registration_id": st.registration_id,
                "embedding": emb
            })
        except Exception:
            continue
    return loaded

@router.post("/detect")
def detect_faces_endpoint(req: LivenessCheckRequest):
    """Detect faces and return bounding boxes and quality metrics."""
    try:
        img = face_detector.decode_base64_image(req.image_base64)
    except Exception as e:
        raise HTTPException(status_code=400, detail="Invalid image input")

    detected = face_detector.detect_faces(img)
    results = []
    for d in detected:
        results.append({
            "bbox": d["bbox"],
            "confidence": d["confidence"],
            "quality": d["quality"],
            "is_aligned": d["is_aligned"]
        })
    return {"faces_count": len(results), "faces": results}

@router.post("/liveness", response_model=LivenessCheckResponse)
def evaluate_liveness_endpoint(req: LivenessCheckRequest):
    """Evaluate anti-spoofing criteria on a face image."""
    try:
        img = face_detector.decode_base64_image(req.image_base64)
    except Exception as e:
        raise HTTPException(status_code=400, detail="Invalid image")

    detected = face_detector.detect_faces(img)
    if not detected:
        return {
            "is_live": False,
            "liveness_score": 0.0,
            "laplacian_variance": 0.0,
            "high_freq_ratio": 0.0,
            "attack_type_detected": "none",
            "message": "No face detected in submitted frame"
        }

    face_roi = detected[0]["raw_roi"]
    liveness_res = anti_spoofing_engine.evaluate_liveness(face_roi)

    return {
        "is_live": liveness_res["is_live"],
        "liveness_score": liveness_res["liveness_score"],
        "laplacian_variance": liveness_res["laplacian_variance"],
        "high_freq_ratio": liveness_res["high_freq_ratio"],
        "attack_type_detected": liveness_res["attack_type"],
        "message": liveness_res["message"]
    }

@router.post("/verify-frame", response_model=RecognitionFrameResponse)
def verify_video_frame(
    req: FaceRecognitionFrameRequest,
    db: Session = Depends(get_db)
):
    """
    Main Real-time AI Face Recognition & Live Attendance Marking pipeline:
    1. Detects faces
    2. Runs Anti-Spoofing / PAD checks
    3. Extracts 512-D ArcFace biometric embeddings
    4. Matches against registered encrypted templates
    5. Marks attendance if session is active (with duplicate prevention)
    6. Logs audit and verification outcomes
    """
    start_time = time.time()
    try:
        frame_bgr = face_detector.decode_base64_image(req.image_base64)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid base64 video frame")

    detected_faces = face_detector.detect_faces(frame_bgr)
    templates = _load_active_student_templates(db)

    matches = []
    unknown_count = 0
    warning = None

    if len(detected_faces) > 1:
        warning = f"Multiple faces detected ({len(detected_faces)})."

    for face in detected_faces:
        bbox = BoundingBox(**face["bbox"])
        aligned_chip = face["face_chip"]
        raw_roi = face["raw_roi"]

        # 1. Anti-Spoofing / Liveness Check
        liveness = anti_spoofing_engine.evaluate_liveness(raw_roi)
        is_live = liveness["is_live"]
        live_score = liveness["liveness_score"]

        # Log liveness test
        l_log = LivenessLog(
            session_id=req.session_id,
            liveness_score=live_score,
            laplacian_variance=liveness["laplacian_variance"],
            frequency_ratio=liveness["high_freq_ratio"],
            challenge_type="passive_multi_spectral",
            passed=is_live
        )
        db.add(l_log)

        # 2. Extract Embedding & Match
        query_emb = face_embedder.compute_embedding(aligned_chip)
        match_result = face_matcher.find_best_match(query_emb, templates)

        student_id = match_result["student_id"]
        is_matched = match_result["matched"]
        similarity = match_result["similarity"]
        confidence = match_result["confidence_percentage"]

        att_status = None

        if is_matched:
            # If liveness required and failed, deny attendance marking
            if req.require_liveness and not is_live:
                rec_log = RecognitionLog(
                    session_id=req.session_id,
                    student_id=student_id,
                    similarity_score=similarity,
                    threshold_used=face_matcher.threshold,
                    outcome="rejected_liveness"
                )
                db.add(rec_log)
                att_status = "rejected_spoof"
            else:
                # Identity and Liveness verified!
                rec_log = RecognitionLog(
                    session_id=req.session_id,
                    student_id=student_id,
                    similarity_score=similarity,
                    threshold_used=face_matcher.threshold,
                    outcome="recognized"
                )
                db.add(rec_log)

                # If session_id provided, mark attendance automatically
                if req.session_id:
                    att_res = attendance_engine.mark_attendance(
                        db=db,
                        session_id=req.session_id,
                        student_id=student_id,
                        verification_score=similarity,
                        liveness_score=live_score,
                        marked_by="face_recognition"
                    )
                    att_status = "already_marked" if att_res.get("is_duplicate") else att_res.get("status", "present")

            matches.append(RecognitionMatch(
                student_id=student_id,
                registration_id=match_result["registration_id"],
                full_name=match_result["full_name"],
                similarity=similarity,
                confidence_percentage=confidence,
                is_match=True,
                bbox=bbox,
                liveness_score=live_score,
                is_live=is_live,
                attendance_status=att_status
            ))
        else:
            unknown_count += 1
            rec_log = RecognitionLog(
                session_id=req.session_id,
                student_id=None,
                similarity_score=similarity,
                threshold_used=face_matcher.threshold,
                outcome="unknown_face"
            )
            db.add(rec_log)

            matches.append(RecognitionMatch(
                student_id=0,
                registration_id="UNKNOWN",
                full_name="Unknown Person",
                similarity=similarity,
                confidence_percentage=confidence,
                is_match=False,
                bbox=bbox,
                liveness_score=live_score,
                is_live=is_live,
                attendance_status="unknown"
            ))

    db.commit()
    elapsed_ms = (time.time() - start_time) * 1000.0

    return RecognitionFrameResponse(
        timestamp=datetime.utcnow(),
        faces_detected=len(detected_faces),
        matches=matches,
        unknown_faces=unknown_count,
        processing_time_ms=round(elapsed_ms, 2),
        warning=warning
    )

