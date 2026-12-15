import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import create_token, hash_password, verify_password
from app.database import get_db
from app.models.models import User
from app.schemas.schemas import AuthRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["Авторизация"])
logger = logging.getLogger("app")


@router.post("/register", status_code=201)
async def register(data: AuthRequest, db: AsyncSession = Depends(get_db)):
    exists = await db.execute(select(User).where(User.username == data.username))
    if exists.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Такой пользователь уже существует")

    user = User(username=data.username, password_hash=hash_password(data.password))
    db.add(user)
    await db.commit()
    logger.info(f"Зарегистрирован пользователь: {data.username}")
    return {"message": "Регистрация прошла успешно"}


@router.post("/login", response_model=TokenResponse)
async def login(data: AuthRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == data.username))
    user = result.scalar_one_or_none()

    if not user or not verify_password(data.password, user.password_hash):
        logger.warning(f"Неудачный вход: {data.username}")
        raise HTTPException(status_code=401, detail="Неверный логин или пароль")

    token = create_token(user.id)
    logger.info(f"Вход выполнен: {user.username}")
    return TokenResponse(access_token=token, username=user.username)
