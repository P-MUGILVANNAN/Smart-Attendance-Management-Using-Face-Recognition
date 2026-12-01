from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.core.security import (
    verify_password, get_password_hash, create_access_token, create_refresh_token, decode_token
)
from backend.app.models.models import User, Role
from backend.app.schemas.schemas import (
    LoginRequest, Token, ForgotPasswordRequest, ResetPasswordRequest, UserResponse
)
from backend.app.api.deps import get_current_user, log_audit

router = APIRouter()

@router.post("/login", response_model=Token)
def login(
    login_data: LoginRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == login_data.email).first()
    if not user or not verify_password(login_data.password, user.hashed_password):
        log_audit(
            db, action="LOGIN_FAILED",
            details=f"Failed login attempt for email {login_data.email}",
            ip_address=request.client.host if request.client else None
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user account")

    user.last_login_at = datetime.utcnow()
    db.commit()

    role_name = user.role.name if user.role else "student"
    access_token = create_access_token(subject=user.id, role=role_name)
    refresh_token = create_refresh_token(subject=user.id, role=role_name)

    log_audit(
        db, action="LOGIN_SUCCESS", user_id=user.id,
        details=f"User {user.email} logged in with role {role_name}",
        ip_address=request.client.host if request.client else None
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "role": role_name,
        "user_id": user.id,
        "full_name": user.full_name,
        "email": user.email
    }

@router.post("/logout")
def logout(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    log_audit(
        db, action="LOGOUT", user_id=current_user.id,
        details=f"User {current_user.email} logged out",
        ip_address=request.client.host if request.client else None
    )
    return {"message": "Successfully logged out"}

@router.post("/refresh")
def refresh_token(refresh_token: str, db: Session = Depends(get_db)):
    try:
        payload = decode_token(refresh_token)
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")
        user_id = int(payload.get("sub"))
        user = db.query(User).filter(User.id == user_id).first()
        if not user or not user.is_active:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User inactive or not found")

        role_name = user.role.name if user.role else "student"
        new_access_token = create_access_token(subject=user.id, role=role_name)
        return {"access_token": new_access_token, "token_type": "bearer"}
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate refresh token")

@router.get("/me", response_model=UserResponse)
def get_current_user_profile(current_user: User = Depends(get_current_user)):
    return current_user

@router.post("/forgot-password")
def forgot_password(req: ForgotPasswordRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email).first()
    if not user:
        # Avoid user enumeration in public API
        return {"message": "If this email is registered, a password reset link has been dispatched."}
    
    # Generate temporary reset token (valid for 30 minutes)
    reset_token = create_access_token(
        subject=user.id,
        role="reset",
        expires_delta=timedelta(minutes=30)
    )
    return {
        "message": "Password reset token generated.",
        "reset_token": reset_token
    }

@router.post("/reset-password")
def reset_password(req: ResetPasswordRequest, db: Session = Depends(get_db)):
    try:
        payload = decode_token(req.reset_token)
        user_id = int(payload.get("sub"))
        user = db.query(User).filter(User.id == user_id, User.email == req.email).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid reset request")

        user.hashed_password = get_password_hash(req.new_password)
        db.commit()
        return {"message": "Password reset successful. You may now login."}
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Expired or invalid reset token")

