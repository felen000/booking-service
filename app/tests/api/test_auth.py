import asyncio

from fastapi import status
from httpx import AsyncClient

from app.schemas.users import UserInSchema

user_in = UserInSchema(email="user@mail.ru", password="pass")


class TestAuthRouter:
    async def test_signup(self, client: AsyncClient):
        response = await client.post("/api/auth/signup", json={**user_in.model_dump()})

        assert response.status_code == status.HTTP_200_OK
        assert len(response.cookies["refresh_token"]) > 0
        assert response.json().get("access_token", None) is not None

    async def test_signup_with_existing_name(self, client: AsyncClient):
        await client.post("/api/auth/signup", json={**user_in.model_dump()})
        response = await client.post("/api/auth/signup", json={**user_in.model_dump()})

        assert response.status_code == status.HTTP_409_CONFLICT

    async def test_login(self, client: AsyncClient):
        await client.post("/api/auth/signup", json={**user_in.model_dump()})
        response = await client.post("/api/auth/login", json={**user_in.model_dump()})

        assert response.status_code == status.HTTP_200_OK
        assert len(response.cookies["refresh_token"]) > 0
        assert response.json().get("access_token", None) is not None

    async def test_login_with_invalid_pass(self, client: AsyncClient):
        await client.post("/api/auth/signup", json={**user_in.model_dump()})

        user_in.password = "invalid"
        response = await client.post("/api/auth/login", json={**user_in.model_dump()})

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    async def test_login_with_invalid_name(self, client: AsyncClient):
        await client.post("/api/auth/signup", json={**user_in.model_dump()})

        user_in.email = "invalid@mail.com"
        response = await client.post("/api/auth/login", json={**user_in.model_dump()})

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    async def test_refresh(self, client: AsyncClient):
        response = await client.post("/api/auth/signup", json={**user_in.model_dump()})
        old_access = response.json().get("access_token")
        refresh = response.cookies["refresh_token"]
        client.cookies = {"refresh_token": refresh}

        await asyncio.sleep(1)

        response = await client.post("/api/auth/refresh")
        new_access = response.json().get("access_token", None)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.cookies["refresh_token"]) > 0
        assert new_access is not None
        assert new_access != old_access

    async def test_logout(self, client: AsyncClient):
        response = await client.post("/api/auth/signup", json={**user_in.model_dump()})
        refresh = response.cookies["refresh_token"]
        client.cookies = {"refresh_token": refresh}

        response = await client.post("/api/auth/logout")

        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert response.cookies.get("access_token", None) is None
