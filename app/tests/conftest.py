from collections.abc import AsyncIterator

from httpx import ASGITransport, AsyncClient
from pytest import fixture
from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import Session, SessionTransaction

from app.config import settings
from app.database import get_session
from app.main import app
from app.models import *
from app.schemas.users import UserInSchema

test_engine = create_async_engine(settings.TEST_DATABASE_DSN)

test_session_maker = async_sessionmaker(bind=test_engine, autoflush=False)


@fixture(scope="session", autouse=True)
async def setup_db() -> AsyncIterator[None]:
    async with test_engine.begin() as conn:
        await conn.run_sync(BaseModel.metadata.drop_all)
        await conn.run_sync(BaseModel.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(BaseModel.metadata.drop_all)


@fixture()
async def test_session():
    async with test_engine.connect() as conn:
        transaction = await conn.begin()

        async with test_session_maker(bind=conn) as session:
            await session.begin_nested()

            @event.listens_for(session.sync_session, "after_transaction_end")
            def end_savepoint(session: Session, transaction: SessionTransaction):
                if not session.in_nested_transaction():
                    session.begin_nested()

            yield session

        await transaction.rollback()
    # TODO: this fixture return the same function for all clients, make functions that returns session, but doesn't rollback all


@fixture()
async def client(test_session: AsyncSession):
    async def override_session():
        yield test_session

    app.dependency_overrides[get_session] = override_session

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="https://test",
    ) as c:
        yield c

    app.dependency_overrides.clear()


@fixture
async def get_authorized_client(test_session):
    clients = []

    async def override_session():
        yield test_session

    app.dependency_overrides[get_session] = override_session

    async def _client(email: str, password: str) -> AsyncClient:

        user_in = UserInSchema(email=email, password=password)
        client = AsyncClient(
            transport=ASGITransport(app=app),
            base_url="https://test",
        )
        response = await client.post("/api/auth/signup", json={**user_in.model_dump()})
        token = response.json().get("access_token", None)

        client.headers = {"Authorization": f"Bearer {token}"}
        clients.append(client)
        return client

    yield _client
    for c in clients:
        await c.aclose()
    app.dependency_overrides.clear()


@fixture
async def get_authorized_race_client():
    clients = []

    async def override_sesssion():
        async with test_session_maker() as session:
            print("SESSION:", id(session))
            yield session

    app.dependency_overrides[get_session] = override_sesssion

    async def _client(email: str, password: str) -> AsyncClient:

        user_in = UserInSchema(email=email, password=password)
        client = AsyncClient(
            transport=ASGITransport(app=app),
            base_url="https://test",
        )
        response = await client.post("/api/auth/signup", json={**user_in.model_dump()})
        token = response.json().get("access_token", None)

        client.headers = {"Authorization": f"Bearer {token}"}
        clients.append(client)
        return client

    yield _client
    for c in clients:
        await c.aclose()
    app.dependency_overrides.clear()


@fixture
async def authorized_client_1(get_authorized_client):
    client = await get_authorized_client("user@mail.ru", "passs")
    return client


@fixture
async def authorized_client_2(get_authorized_client) -> AsyncClient:
    client = await get_authorized_client("user2@mail.ru", "passs")
    return client
