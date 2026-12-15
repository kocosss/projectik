from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, field_validator


class AuthRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=4, max_length=100)

    @field_validator("username", "password")
    @classmethod
    def not_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Поле не может быть пустым")
        return value.strip()


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str


class SessionResponse(BaseModel):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MessageCreate(BaseModel):
    session_id: int = Field(gt=0)
    text: str = Field(min_length=1, max_length=1000)

    @field_validator("text")
    @classmethod
    def text_not_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Сообщение не может быть пустым")
        return cleaned


class MessageOut(BaseModel):
    id: int
    sender: str
    text: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BotReplyResponse(BaseModel):
    user_message: MessageOut
    bot_message: MessageOut
