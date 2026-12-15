import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.database import Base, get_db
from app.main import app


@pytest_asyncio.fixture
async def client():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    TestSession = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async def override_get_db():
        async with TestSession() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()
    await engine.dispose()


async def get_auth_headers(client: AsyncClient) -> dict:
    await client.post("/auth/register", json={"username": "student", "password": "123456"})
    res = await client.post("/auth/login", json={"username": "student", "password": "123456"})
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_create_session(client: AsyncClient):
    headers = await get_auth_headers(client)
    res = await client.post("/chat/session", headers=headers)
    assert res.status_code == 201
    assert res.json()["id"] == 1


@pytest.mark.asyncio
async def test_send_message(client: AsyncClient):
    headers = await get_auth_headers(client)
    session_res = await client.post("/chat/session", headers=headers)
    session_id = session_res.json()["id"]

    msg_res = await client.post(
        "/chat/message",
        headers=headers,
        json={"session_id": session_id, "text": "Как подключить Wi-Fi?"},
    )
    assert msg_res.status_code == 200
    data = msg_res.json()
    assert data["user_message"]["text"] == "Как подключить Wi-Fi?"
    assert "College-Student" in data["bot_message"]["text"]


@pytest.mark.asyncio
async def test_get_history(client: AsyncClient):
    headers = await get_auth_headers(client)
    session_res = await client.post("/chat/session", headers=headers)
    session_id = session_res.json()["id"]

    await client.post(
        "/chat/message",
        headers=headers,
        json={"session_id": session_id, "text": "Где расписание?"},
    )

    history_res = await client.get(f"/chat/history/{session_id}", headers=headers)
    assert history_res.status_code == 200
    messages = history_res.json()
    assert len(messages) == 3  # приветствие + вопрос + ответ
