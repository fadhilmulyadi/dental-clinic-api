from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from passlib.context import CryptContext

from database import get_database_session
from models.user import User
from schemas.user import UserCreate, UserLogin, UserResponse
from auth.jwt_handler import create_access_token

router = APIRouter(prefix="/auth", tags=["Authentication"])

password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_user(
    user_data: UserCreate,
    database_session: Session = Depends(get_database_session),
):
    existing_username = database_session.query(User).filter(User.username == user_data.username).first()
    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username is already registered",
        )

    existing_email = database_session.query(User).filter(User.email == user_data.email).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is already registered",
        )

    new_user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=password_context.hash(user_data.password),
        role=user_data.role,
    )

    database_session.add(new_user)
    database_session.commit()
    database_session.refresh(new_user)

    return {
        "status": "success",
        "message": "User registered successfully",
        "data": UserResponse.model_validate(new_user).model_dump(),
    }


@router.post("/login")
def login_user(
    login_data: UserLogin,
    database_session: Session = Depends(get_database_session),
):
    found_user = database_session.query(User).filter(User.username == login_data.username).first()

    if not found_user or not password_context.verify(login_data.password, found_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    if not found_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is deactivated",
        )

    access_token = create_access_token(data={"sub": found_user.id, "role": found_user.role.value})

    return {
        "status": "success",
        "message": "Login successful",
        "data": {
            "access_token": access_token,
            "token_type": "bearer",
        },
    }
