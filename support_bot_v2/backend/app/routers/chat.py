import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_user
from app.database import get_db
from app.models.models import Message, Session, User
from app.schemas.schemas import (
    BotReplyResponse,
    MessageCreate,
    MessageOut,
    SessionResponse,
)
from app.services.bot import get_bot_answer

router = APIRouter(prefix="/chat", tags=["Чат"])
logger = logging.getLogger("app")


async def check_session_owner(session_id: int, user: User, db: AsyncSession) -> Session:
    result = await db.execute(select(Session).where(Session.id == session_id))
    chat_session = result.scalar_one_or_none()

    if not chat_session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")
    if chat_session.user_id != user.id:
        raise HTTPException(status_code=403, detail="Нет доступа к этой сессии")

    return chat_session


@router.post("/session", response_model=SessionResponse, status_code=201)
async def create_session(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    new_session = Session(user_id=user.id)
    db.add(new_session)
    await db.commit()
    await db.refresh(new_session)

    # Приветственное сообщение бота
    welcome = Message(
        session_id=new_session.id,
        sender="bot",
        text="Здравствуйте! Чем я могу помочь? (пароль, Wi-Fi, расписание, справка)",
    )
    db.add(welcome)
    await db.commit()

    logger.info(f"Создана сессия {new_session.id} для {user.username}")
    return new_session


@router.post("/message", response_model=BotReplyResponse)
async def send_message(
    data: MessageCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    chat_session = await check_session_owner(data.session_id, user, db)

    user_msg = Message(session_id=chat_session.id, sender="user", text=data.text)
    bot_msg = Message(
        session_id=chat_session.id,
        sender="bot",
        text=get_bot_answer(data.text),
    )

    db.add_all([user_msg, bot_msg])
    await db.commit()
    await db.refresh(user_msg)
    await db.refresh(bot_msg)

    return BotReplyResponse(user_message=user_msg, bot_message=bot_msg)


@router.get("/history/{session_id}", response_model=list[MessageOut])
async def get_history(
    session_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await check_session_owner(session_id, user, db)

    result = await db.execute(
        select(Message).where(Message.session_id == session_id).order_by(Message.id)
    )
    return result.scalars().all()
