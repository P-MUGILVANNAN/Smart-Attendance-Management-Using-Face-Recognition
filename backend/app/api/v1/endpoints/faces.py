import os
import cv2
from datetime import datetime
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.core.database import get_db
from backend.app.core.security import encrypt_embedding, decrypt_embedding
from backend.app.models.models import Student, FaceProfile, FaceTemplate, User
from backend.app.schemas.schemas import FaceEnrollRequest, FaceEnrollResponse
from backend.app.face_recognition.face_detector import face_detector
from backend.app.face_recognition.face_embedder import face_embedder
from backend.app.api.deps import require_faculty_or_admin, require_any_authenticated, log_audit

router = APIRouter()

@router.post("/enroll", response_model=FaceEnrollResponse)
def enroll_student_faces(
    req: FaceEnrollRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_faculty_or_admin)
):
    student = db.query(Student).filter(Student.id == req.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    if not req.biometric_consent:
        raise HTTPException(
            status_code=400,
            detail="Biometric consent is mandatory before enrolling facial templates."
        )

    student.biometric_consent = True
    student.consent_date = datetime.utcnow()

    # Clear previous templates if re-enrolling
    existing_profile = db.query(FaceProfile).filter(FaceProfile.student_id == student.id).first()
    if existing_profile:
        db.delete(existing_profile)
        db.flush()

    face_profile = FaceProfile(
        student_id=student.id,
        total_samples=0,
        quality_score=0.0,
        is_active=True,
        enrolled_at=datetime.utcnow()
    )
    db.add(face_profile)
    db.flush()

    valid_templates = 0
    total_quality = 0.0

    for idx, sample in enumerate(req.images):
        try:
            img = face_detector.decode_base64_image(sample.image_base64)
        except Exception as e:
            continue

        detected = face_detector.detect_faces(img)
        if len(detected) == 0:
            continue # No face detected in this frame
        if len(detected) > 1:
            continue # Multiple faces present in enrollment sample - reject for security

        target_face = detected[0]
        quality = target_face["quality"]
        if not quality["is_valid"]:
            continue # Quality check failed (too blurry or poor lighting)

        aligned_chip = target_face["face_chip"]
        embedding = face_embedder.compute_embedding(aligned_chip)

        # Encrypt the 512-D embedding
        encrypted_str = encrypt_embedding(embedding)

        template = FaceTemplate(
            face_profile_id=face_profile.id,
            student_id=student.id,
            embedding_encrypted=encrypted_str,
            model_version="ArcFace-512D-v1",
            pose_label=sample.pose_label or "frontal",
            quality_metric=quality["sharpness"]
        )
        db.add(template)
        valid_templates += 1
        total_quality += quality["sharpness"]

        # Save first valid chip as student profile thumbnail
        if valid_templates == 1:
            thumb_path = os.path.join(settings.FACES_DIR, f"student_{student.id}.jpg")
            cv2.imwrite(thumb_path, aligned_chip)
            student.profile_photo_url = f"/api/v1/faces/photo/{student.id}"

    if valid_templates == 0:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Failed to extract valid face templates. Ensure proper lighting, single face, and adequate camera resolution."
        )

    avg_qual = round(total_quality / valid_templates, 2)
    face_profile.total_samples = valid_templates
    face_profile.quality_score = avg_qual
    db.commit()

    log_audit(
        db, action="ENROLL_BIOMETRICS", user_id=current_user.id,
        entity_type="FaceProfile", entity_id=str(face_profile.id),
        details=f"Enrolled {valid_templates} biometric face templates for {student.registration_id}"
    )

    return {
        "success": True,
        "student_id": student.id,
        "registration_id": student.registration_id,
        "samples_enrolled": valid_templates,
        "average_quality": avg_qual,
        "message": f"Successfully enrolled {valid_templates} biometric face templates."
    }

@router.get("/{student_id}")
def get_student_face_profile(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_any_authenticated)
):
    profile = db.query(FaceProfile).filter(FaceProfile.student_id == student_id).first()
    if not profile:
        return {"has_profile": False, "student_id": student_id}

    return {
        "has_profile": True,
        "student_id": student_id,
        "total_samples": profile.total_samples,
        "quality_score": profile.quality_score,
        "is_active": profile.is_active,
        "enrolled_at": profile.enrolled_at.isoformat() if profile.enrolled_at else None,
        "last_verified_at": profile.last_verified_at.isoformat() if profile.last_verified_at else None
    }

@router.delete("/{student_id}")
def delete_biometric_profile(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_faculty_or_admin)
):
    """Consent revocation and biometric template deletion (compliance with privacy regulations)."""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    profile = db.query(FaceProfile).filter(FaceProfile.student_id == student_id).first()
    if profile:
        db.delete(profile)

    student.biometric_consent = False
    student.consent_date = None
    student.profile_photo_url = None

    # Remove stored photo file if exists
    photo_file = os.path.join(settings.FACES_DIR, f"student_{student.id}.jpg")
    if os.path.exists(photo_file):
        try:
            os.remove(photo_file)
        except Exception:
            pass

    db.commit()
    log_audit(
        db, action="DELETE_BIOMETRICS", user_id=current_user.id,
        entity_type="FaceProfile", entity_id=str(student_id),
        details=f"Withdrawn biometric consent and deleted all templates for student {student.registration_id}"
    )

    return {"message": "Biometric templates and enrollment records deleted successfully."}

