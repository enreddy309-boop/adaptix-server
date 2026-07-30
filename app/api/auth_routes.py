from datetime import datetime, timedelta
import jwt
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, UserSession
from app.schemas import LoginRequest, LoginResponse, AuthUser
from app.auth import (
    verify_password,
    create_access_token,
    create_refresh_token,
    set_auth_cookies,
    clear_auth_cookies,
    get_current_user_from_cookie
)
from app.config import settings

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/login", response_model=LoginResponse)
def login(request_data: LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == request_data.username).first()

    print("Username received:", request_data.username)
    print("DB URL:", db.bind.url)
    print("User found:", user)
    print("DB URL:", db.bind.url)

    if not user or not verify_password(request_data.password, user.password_hash):
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"message": "Invalid username or passwordmmmmm"}
        )
    
    # Update last login time
    now_dt = datetime.utcnow()
    user.last_login = now_dt
    db.commit()
    db.refresh(user)

    # Create tokens
    access_token = create_access_token({"sub": user.username, "id": user.id, "role": user.role})
    refresh_token = create_refresh_token({"sub": user.username, "id": user.id})

    # Store refresh token in MySQL session table
    expires_at = now_dt + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    new_session = UserSession(
        user_id=user.id,
        refresh_token=refresh_token,
        expires_at=expires_at
    )
    db.add(new_session)
    db.commit()

    # Form response & set cookies
    user_dto = AuthUser(
        id=user.id,
        name=user.name,
        username=user.username,
        role=user.role,
        lastLogin=user.last_login.strftime("%Y-%m-%dT%H:%M:%SZ") if user.last_login else now_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    )
    
    res = JSONResponse(content={"message":"Successfully LoggedIn","user": user_dto.model_dump()})
    set_auth_cookies(res, access_token, refresh_token)
    return res

@router.get("/me", response_model=AuthUser)
def get_me(request: Request, db: Session = Depends(get_db)):
    try:
        current_user = get_current_user_from_cookie(request, db)
        return AuthUser(
            id=current_user.id,
            name=current_user.name,
            username=current_user.username,
            role=current_user.role,
            lastLogin=current_user.last_login.strftime("%Y-%m-%dT%H:%M:%SZ") if current_user.last_login else datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        )
    except HTTPException:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"message": "Unauthorized"}
        )

@router.post("/refresh")
def refresh_token(request: Request, db: Session = Depends(get_db)):
    refresh_token_val = request.cookies.get("refreshToken")
    if not refresh_token_val:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"message": "Refresh token expired"}
        )
    
    try:
        payload = jwt.decode(refresh_token_val, settings.JWT_REFRESH_SECRET_KEY, algorithms=[settings.ALGORITHM])
        if payload.get("type") != "refresh":
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"message": "Refresh token expired"}
            )
        username: str = payload.get("sub")
    except jwt.PyJWTError:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"message": "Refresh token expired"}
        )

    # Verify session in DB
    session = db.query(UserSession).filter(UserSession.refresh_token == refresh_token_val).first()
    if not session or session.expires_at < datetime.utcnow():
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"message": "Refresh token expired"}
        )

    user = db.query(User).filter(User.username == username).first()
    if not user:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"message": "Refresh token expired"}
        )

    new_access_token = create_access_token({"sub": user.username, "id": user.id, "role": user.role})
    res = JSONResponse(content={"message": "Token refreshed"})
    
    # Set new access token cookie
    res.set_cookie(
        key="accessToken",
        value=new_access_token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )
    return res

@router.post("/logout")
def logout(request: Request, db: Session = Depends(get_db)):
    refresh_token_val = request.cookies.get("refreshToken")
    if refresh_token_val:
        db.query(UserSession).filter(UserSession.refresh_token == refresh_token_val).delete()
        db.commit()

    res = JSONResponse(content={"message": "Logged out successfully"})
    clear_auth_cookies(res)
    return res