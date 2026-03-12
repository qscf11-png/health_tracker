from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select
from app.database import get_session
from app.models import User, UserCreate, UserRead, Token
from app.core.security import get_password_hash, verify_password, create_access_token, settings
from datetime import timedelta

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserRead)
def register_user(user_create: UserCreate, session: Session = Depends(get_session)):
    print(f"Registering user: {user_create.username}")
    try:
        # 檢查是否已存在
        existing_user = session.exec(select(User).where((User.username == user_create.username) | (User.email == user_create.email))).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="Username or email already registered")
        
        print("Hashing password...")
        hashed_password = get_password_hash(user_create.password)
        print("Password hashed successfully")
        
        user = User(
            username=user_create.username,
            email=user_create.email,
            hashed_password=hashed_password,
            gender=user_create.gender,
            height_cm=user_create.height_cm,
            target_weight=user_create.target_weight,
            activity_level=user_create.activity_level,
            goal=user_create.goal
        )
        session.add(user)
        session.commit()
        session.refresh(user)
        return user
    except Exception as e:
        print(f"Registration error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")

@router.post("/login", response_model=Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.username == form_data.username)).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}
