from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models.user import User
from app.schemas import (
    RegisterRequest,
    LoginRequest,
    UserProfile,
    TokenResponse
)
from app.utils.security import (
    hash_password,
    verify_password,
    create_access_token
)
from app.utils.auth import get_current_user


router = APIRouter(prefix="/api", tags=["Users"])


@router.post("/signup", response_model=TokenResponse)
def signup(request: RegisterRequest, db: Session = Depends(get_db)):

    email = request.email.strip().lower()

    existing = db.query(User).filter(User.email == email).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    user = User(
        name=request.name,
        email=email,
        password_hash=hash_password(request.password),
        city=request.city,
        address=request.address,
        diet=request.diet,
        allergens=request.allergens,
        budget=request.budget
    )

    db.add(user)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    db.refresh(user)

    return {"token": create_access_token(user.id)}


@router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):

    email = request.email.strip().lower()

    user = db.query(User).filter(User.email == email).first()

    if not user or not verify_password(
        request.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    return {"token": create_access_token(user.id)}


@router.get("/profile")
def profile(user: User = Depends(get_current_user)):

    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "city": user.city,
        "address": user.address,
        "diet": user.diet,
        "allergens": user.allergens,
        "budget": user.budget
    }


@router.post("/eval/token", response_model=TokenResponse)
def evaluation_token(
    request: UserProfile,
    db: Session = Depends(get_db)
):

    user = User(
        name="Evaluation User",
        city=request.city,
        diet=request.diet,
        allergens=request.allergens,
        budget=request.budget
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {"token": create_access_token(user.id)}